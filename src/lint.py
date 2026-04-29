# lint.py - 知识库健康检查模块
# 检测死链、孤立页面、格式问题等

import re
from pathlib import Path
from datetime import datetime
from typing import NamedTuple

from .config import WIKI_DIR


class LintResult(NamedTuple):
    """检查结果"""
    type: str      # 错误类型
    file: str      # 文件名
    message: str   # 错误信息
    line: int = 0  # 行号（可选）


class WikiLinter:
    """知识库健康检查器"""
    
    def __init__(self, wiki_dir: Path = WIKI_DIR):
        self.wiki_dir = Path(wiki_dir)
        self.results: list[LintResult] = []
        self.pages: dict[str, dict] = {}
    
    def run_all_checks(self) -> dict:
        """运行所有检查"""
        print("🔍 开始知识库健康检查...\n")
        
        self.results = []
        self.pages = {}
        
        # 1. 加载所有页面
        self._load_pages()
        
        # 2. 检查死链
        self._check_dead_links()
        
        # 3. 检查孤立页面
        self._check_orphan_pages()
        
        # 4. 检查缺少frontmatter
        self._check_frontmatter()
        
        # 5. 检查格式问题
        self._check_formatting()
        
        return self._generate_report()
    
    def _load_pages(self) -> None:
        """加载所有wiki页面"""
        for md_file in self.wiki_dir.glob("*.md"):
            if md_file.name in ["index.md", "log.md"]:
                continue
            
            content = md_file.read_text(encoding="utf-8")
            title = self._extract_title(content, md_file.stem)
            
            self.pages[md_file.stem] = {
                "path": md_file,
                "title": title,
                "content": content,
                "links": self._extract_links(content),
                "backlinks": [],  # 反向链接
            }
        
        # 统计反向链接
        for name, page in self.pages.items():
            for link in page["links"]:
                if link in self.pages:
                    self.pages[link]["backlinks"].append(name)
        
        print(f"📚 已加载 {len(self.pages)} 个页面")
    
    def _extract_title(self, content: str, default: str) -> str:
        """提取页面标题"""
        lines = content.split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()
        return default
    
    def _extract_links(self, content: str) -> list[str]:
        """提取 [[wiki链接]]"""
        pattern = r'\[\[([^\]]+)\]\]'
        matches = re.findall(pattern, content)
        
        # 清理链接名（去除#号、别名等）
        links = []
        for match in matches:
            # 处理 [[标题|别名]] 格式
            if "|" in match:
                match = match.split("|")[0]
            links.append(match.strip())
        
        return list(set(links))
    
    def _check_dead_links(self) -> None:
        """检查死链"""
        print("🔗 检查死链...")
        
        dead_count = 0
        for name, page in self.pages.items():
            for link in page["links"]:
                # 检查链接是否指向存在的页面
                link_normalized = self._normalize_title(link)
                exists = any(
                    self._normalize_title(p.get("title", "")) == link_normalized
                    for p in self.pages.values()
                )
                
                # 也检查文件名
                if not exists:
                    exists = any(
                        self._normalize_title(p) == link_normalized
                        for p in self.pages.keys()
                    )
                
                if not exists:
                    self.results.append(LintResult(
                        type="dead_link",
                        file=name + ".md",
                        message=f"链接指向不存在的页面: [[{link}]]"
                    ))
                    dead_count += 1
        
        print(f"   发现 {dead_count} 个死链")
    
    def _check_orphan_pages(self) -> None:
        """检查孤立页面（没有被任何页面链接）"""
        print("📄 检查孤立页面...")
        
        orphans = []
        for name, page in self.pages.items():
            # 没有正向链接，也没有反向链接
            if not page["links"] and not page["backlinks"]:
                orphans.append(name)
        
        for orphan in orphans:
            self.results.append(LintResult(
                type="orphan",
                file=orphan + ".md",
                message="孤立页面：没有被任何页面链接"
            ))
        
        print(f"   发现 {len(orphans)} 个孤立页面")
    
    def _check_frontmatter(self) -> None:
        """检查缺少frontmatter的页面"""
        print("📋 检查YAML frontmatter...")
        
        missing = 0
        for name, page in self.pages.items():
            if not page["content"].startswith("---"):
                self.results.append(LintResult(
                    type="missing_frontmatter",
                    file=name + ".md",
                    message="缺少YAML frontmatter"
                ))
                missing += 1
        
        print(f"   发现 {missing} 个页面缺少frontmatter")
    
    def _check_formatting(self) -> None:
        """检查格式问题"""
        print("📝 检查格式问题...")
        
        issues = 0
        for name, page in self.pages.items():
            content = page["content"]
            
            # 检查空内容
            if len(content.strip()) < 50:
                self.results.append(LintResult(
                    type="empty_content",
                    file=name + ".md",
                    message="页面内容过少（少于50字符）"
                ))
                issues += 1
            
            # 检查没有摘要部分
            if "## 摘要" not in content and "# 摘要" not in content:
                if page["path"].name != "index.md":
                    self.results.append(LintResult(
                        type="missing_summary",
                        file=name + ".md",
                        message="缺少摘要部分（建议添加 ## 摘要）"
                    ))
                    issues += 1
        
        print(f"   发现 {issues} 个格式问题")
    
    def _normalize_title(self, title: str) -> str:
        """标准化标题用于比较"""
        return re.sub(r'[^\w\u4e00-\u9fff]', '', title.lower())
    
    def _generate_report(self) -> dict:
        """生成检查报告"""
        print("\n" + "="*50)
        
        if not self.results:
            print("✅ 太好了！没有发现问题")
            return {"status": "clean", "issues": 0, "results": []}
        
        # 按类型分组
        by_type = {}
        for r in self.results:
            if r.type not in by_type:
                by_type[r.type] = []
            by_type[r.type].append(r)
        
        print(f"⚠️  发现 {len(self.results)} 个问题:\n")
        
        for type_name, items in by_type.items():
            print(f"📌 {type_name} ({len(items)}个):")
            for item in items[:5]:  # 只显示前5个
                print(f"   • {item.file}: {item.message}")
            if len(items) > 5:
                print(f"   ... 还有 {len(items) - 5} 个")
            print()
        
        # 保存报告
        report_path = self.wiki_dir / "lint_report.md"
        self._save_report(report_path, by_type)
        
        return {
            "status": "issues_found",
            "issues": len(self.results),
            "by_type": {k: len(v) for k, v in by_type.items()},
            "results": self.results
        }
    
    def _save_report(self, path: Path, by_type: dict) -> None:
        """保存检查报告"""
        content = f"""# 知识库健康检查报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 概览

| 问题类型 | 数量 |
|---------|------|
"""
        for type_name, items in by_type.items():
            content += f"| {type_name} | {len(items)} |\n"
        
        content += "\n## 详细问题\n\n"
        
        for type_name, items in by_type.items():
            content += f"### {type_name}\n\n"
            for item in items:
                content += f"- **{item.file}**: {item.message}\n"
            content += "\n"
        
        path.write_text(content, encoding="utf-8")
        print(f"📄 报告已保存: {path}")


def main():
    """命令行入口"""
    print()
    linter = WikiLinter()
    result = linter.run_all_checks()
    
    if result["status"] == "clean":
        print("\n✨ 知识库状态良好！")


if __name__ == "__main__":
    main()
