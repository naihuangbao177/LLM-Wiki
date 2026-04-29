# compile.py - 知识库编译模块（核心）
# 调用长上下文LLM编译知识库，提取实体、建立链接

import json
import sys
import re
import time
from pathlib import Path
from datetime import datetime
from typing import Optional

from openai import OpenAI

from .config import (
    LLM_CONFIG, LLM_PROVIDER, DEFAULT_SYSTEM_PROMPT,
    RAW_DIR, WIKI_DIR, COMPILE_CONFIG
)


class WikiCompiler:
    """知识库编译器：使用LLM将原始文档编译为结构化wiki"""
    
    def __init__(self, provider: str = LLM_PROVIDER):
        self.provider = provider
        self.config = LLM_CONFIG.get(provider, LLM_CONFIG["deepseek"])
        
        if not self.config.get("api_key"):
            raise ValueError(f"请设置 {provider.upper()}_API_KEY 环境变量")
        
        self.client = OpenAI(
            api_key=self.config["api_key"],
            base_url=self.config["base_url"]
        )
        
        self.raw_dir = Path(RAW_DIR)
        self.wiki_dir = Path(WIKI_DIR)
        self.wiki_dir.mkdir(exist_ok=True)
    
    def compile_all(self, force: bool = False) -> dict:
        """编译所有raw文档到wiki"""
        raw_files = list(self.raw_dir.glob("*.md")) + list(self.raw_dir.glob("*.txt"))
        
        if not raw_files:
            return {"status": "empty", "message": "没有找到原始文档"}
        
        print(f"📚 发现 {len(raw_files)} 个原始文档")
        
        # 逐篇编译，避免单次内容过长导致输出截断
        all_wiki_pages = []
        for i, f in enumerate(raw_files):
            content = f.read_text(encoding="utf-8")
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    content = parts[2].strip()
            doc_content = f"# {f.stem}\n\n{content}"
            print(f"  📝 [{i+1}/{len(raw_files)}] 编译: {f.name} ({len(doc_content)}字符)")
            
            wiki_pages = self._call_llm_compile(doc_content, force)
            all_wiki_pages.extend(wiki_pages)
            print(f"    → 生成 {len(wiki_pages)} 个wiki页面")
        
        # 保存wiki页面
        saved = self._save_wiki_pages(all_wiki_pages)
        
        # 更新索引和日志
        self._update_index(all_wiki_pages)
        self._update_log(f"编译完成: {saved} 个页面")
        
        return {
            "status": "success",
            "pages_created": saved,
            "total_content_chars": sum(f.read_text(encoding="utf-8").__len__() for f in raw_files)
        }
    
    def _load_all_raw_docs(self, files: list[Path]) -> str:
        """加载所有原始文档"""
        separator = COMPILE_CONFIG["chunk_separator"]
        contents = []
        
        for f in files:
            content = f.read_text(encoding="utf-8")
            # 移除YAML frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    content = parts[2].strip()
            contents.append(f"# {f.stem}\n\n{content}")
        
        return separator.join(contents)
    
    def _call_llm_compile(self, content: str, force: bool = False) -> list[dict]:
        """调用LLM编译知识库"""
        print(f"🤖 调用 {self.provider} 编译知识库...")
        
        compile_prompt = self._build_compile_prompt(content, force)
        
        max_tokens = self.config.get("max_tokens", 8192)
        
        response = self.client.chat.completions.create(
            model=self.config["model"],
            messages=[
                {"role": "system", "content": DEFAULT_SYSTEM_PROMPT},
                {"role": "user", "content": compile_prompt}
            ],
            temperature=self.config.get("temperature", 0.7),
            max_tokens=max_tokens,
        )
        
        result_text = response.choices[0].message.content
        
        # 解析LLM返回的JSON
        return self._parse_compile_result(result_text)
    
    def _build_compile_prompt(self, content: str, force: bool) -> str:
        """构建编译Prompt"""
        return f"""请分析以下文档内容，提取关键实体和概念，构建一个结构化的知识库。

## 文档内容
{content[:50000] if len(content) > 50000 else content}

## 任务要求

1. **提取实体**：识别文档中的关键概念、人物、技术、事件等实体
2. **生成页面**：为每个重要实体创建一个独立的Markdown页面
3. **建立链接**：使用 [[页面名]] 格式创建双向链接
4. **包含摘要**：每个页面都要有清晰的摘要说明

## 输出格式

请以JSON格式返回，结构如下：
{{
    "pages": [
        {{
            "title": "实体名称",
            "tags": ["标签1", "标签2"],
            "summary": "简短摘要（1-2句话）",
            "content": "详细说明内容，使用 [[链接]] 引用相关实体",
            "related": ["相关实体1", "相关实体2"],
            "confidence": "high/medium/low"
        }}
    ],
    "concepts": ["核心概念列表"],
    "metadata": {{"entities_count": N, "links_count": N}}
}}

请确保：
- 每个页面都有独特的内容，不是简单重复
- [[链接]] 指向实际存在的实体
- summary 简洁明了，抓住所属本质
- confidence 根据内容确定性判断"""
    
    def _parse_compile_result(self, result_text: str) -> list[dict]:
        """解析LLM返回结果"""
        # 尝试提取JSON
        try:
            # 尝试找到JSON块
            if "```json" in result_text:
                start = result_text.find("```json") + 7
                end = result_text.find("```", start)
                result_text = result_text[start:end]
            elif "```" in result_text:
                start = result_text.find("```") + 3
                end = result_text.find("```", start)
                result_text = result_text[start:end]
            
            data = json.loads(result_text.strip())
            return data.get("pages", [])
        except json.JSONDecodeError:
            print("⚠️ JSON解析失败，尝试按页面分割")
            return self._fallback_parse(result_text)
    
    def _fallback_parse(self, text: str) -> list[dict]:
        """备用解析：按标题分割"""
        pages = []
        current_page = None
        current_content = []
        
        for line in text.split("\n"):
            if line.startswith("# ") and len(line) > 2:
                if current_page:
                    current_page["content"] = "\n".join(current_content)
                    pages.append(current_page)
                current_page = {"title": line[2:].strip(), "content": ""}
                current_content = [line]
            elif current_page is not None:
                current_content.append(line)
        
        if current_page:
            current_page["content"] = "\n".join(current_content)
            pages.append(current_page)
        
        return pages
    
    def _save_wiki_pages(self, pages: list[dict]) -> int:
        """保存wiki页面"""
        saved = 0
        
        for page in pages:
            if not page.get("title"):
                continue
            
            # 清理标题作为文件名
            filename = self._sanitize_filename(page["title"])
            file_path = self.wiki_dir / f"{filename}.md"
            
            # 构建完整Markdown
            content = self._build_wiki_page(page)
            file_path.write_text(content, encoding="utf-8")
            saved += 1
            print(f"  ✅ {page['title']}")
        
        return saved
    
    def _build_wiki_page(self, page: dict) -> str:
        """构建wiki页面Markdown"""
        title = page.get("title", "Untitled")
        tags = page.get("tags", [])
        summary = page.get("summary", "")
        content = page.get("content", "")
        related = page.get("related", [])
        confidence = page.get("confidence", "medium")
        
        # YAML frontmatter
        frontmatter = f"""---
title: {title}
tags: {', '.join(tags) if tags else 'untagged'}
date: {datetime.now().strftime('%Y-%m-%d')}
related: {', '.join(related) if related else 'none'}
confidence: {confidence}
---

"""
        
        # 页面内容
        page_content = f"""# {title}

## 摘要

{summary}

## 详情

{content}

"""
        
        # 相关链接
        if related:
            page_content += "## 相关页面\n\n"
            for r in related:
                page_content += f"- [[{r}]]\n"
        
        return frontmatter + page_content
    
    def _sanitize_filename(self, title: str) -> str:
        """清理标题作为文件名"""
        # 移除不合法字符
        filename = re.sub(r'[<>:"/\\|?*]', '', title)
        # 限制长度
        if len(filename) > 50:
            filename = filename[:50]
        return filename or "untitled"
    
    def _update_index(self, pages: list[dict]) -> None:
        """更新全局索引"""
        index_path = self.wiki_dir / "index.md"
        
        # 按标签分组
        by_tag = {}
        for page in pages:
            tags = page.get("tags", [])
            for tag in tags:
                if tag not in by_tag:
                    by_tag[tag] = []
                by_tag[tag].append(page["title"])
        
        # 构建索引内容
        index_content = f"""---
title: 知识库索引
date: {datetime.now().strftime('%Y-%m-%d')}
pages_count: {len(pages)}
---

# 知识库索引

共 **{len(pages)}** 个页面

## 按标签浏览

"""
        
        for tag, titles in sorted(by_tag.items()):
            index_content += f"\n### #{tag}\n\n"
            for title in titles:
                index_content += f"- [[{title}]]\n"
        
        index_content += "\n## 所有页面\n\n"
        for page in pages:
            index_content += f"- [[{page['title']}]]\n"
        
        index_path.write_text(index_content, encoding="utf-8")
        print(f"\n📋 已更新索引: {index_path}")
    
    def _update_log(self, message: str) -> None:
        """更新操作日志"""
        log_path = self.wiki_dir / "log.md"
        
        existing = ""
        if log_path.exists():
            existing = log_path.read_text(encoding="utf-8")
        
        log_entry = f"\n## {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n{message}\n"
        
        log_path.write_text(existing + log_entry, encoding="utf-8")


def main():
    """命令行入口"""
    import argparse
    # 过滤掉main.py传入的子命令参数，只保留compile自身的参数
    filtered_argv = [a for i, a in enumerate(sys.argv) if i == 0 or a not in ("compile", "ingest", "query", "lint", "export", "pdf", "help")]
    parser = argparse.ArgumentParser(description="编译知识库")
    parser.add_argument("--force", action="store_true", help="强制重新编译")
    parser.add_argument("--provider", default=LLM_PROVIDER, help="LLM提供商")
    args = parser.parse_args(filtered_argv)
    
    print("🚀 开始编译知识库...\n")
    
    compiler = WikiCompiler(provider=args.provider)
    result = compiler.compile_all(force=args.force)
    
    if result["status"] == "success":
        print(f"\n✨ 完成！创建了 {result['pages_created']} 个wiki页面")
    else:
        print(f"\n⚠️ {result.get('message', '未知错误')}")


if __name__ == "__main__":
    main()
