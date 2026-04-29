# export.py - 知识库导出模块
# 支持导出为HTML和PDF格式

import re
from pathlib import Path
from datetime import datetime
from typing import Optional

try:
    from weasyprint import HTML, CSS
    HAS_WEASYPRINT = True
except ImportError:
    HAS_WEASYPRINT = False

from .config import WIKI_DIR


class WikiExporter:
    """知识库导出器"""
    
    def __init__(self, wiki_dir: Path = WIKI_DIR):
        self.wiki_dir = Path(wiki_dir)
    
    def export_html(self, output_path: Optional[Path] = None) -> Path:
        """导出整个知识库为HTML"""
        if output_path is None:
            output_path = self.wiki_dir.parent / "wiki_export.html"
        
        wiki_files = list(self.wiki_dir.glob("*.md"))
        
        if not wiki_files:
            raise ValueError("知识库为空")
        
        # 收集所有页面
        pages_html = []
        for md_file in wiki_files:
            if md_file.name == "index.md":
                continue
            
            content = md_file.read_text(encoding="utf-8")
            html_content = self._convert_markdown_to_html(content)
            title = self._extract_title(content, md_file.stem)
            
            pages_html.append(f"""
            <article class="wiki-page">
                <h2>{title}</h2>
                <div class="content">{html_content}</div>
            </article>
            """)
        
        # 生成完整HTML
        html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>知识库导出</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
            background: #f5f5f5;
        }}
        header {{
            text-align: center;
            margin-bottom: 3rem;
            padding: 2rem;
            background: #2c3e50;
            color: white;
            border-radius: 8px;
        }}
        header h1 {{ font-size: 2rem; }}
        header p {{ opacity: 0.8; margin-top: 0.5rem; }}
        .wiki-page {{
            background: white;
            padding: 2rem;
            margin-bottom: 2rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .wiki-page h2 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 0.5rem;
            margin-bottom: 1rem;
        }}
        .wiki-page .content {{ line-height: 1.8; }}
        .wiki-page h3 {{ color: #34495e; margin: 1.5rem 0 0.5rem; }}
        .wiki-page p {{ margin-bottom: 1rem; }}
        .wiki-page ul, .wiki-page ol {{ margin-left: 1.5rem; margin-bottom: 1rem; }}
        .wiki-page li {{ margin-bottom: 0.25rem; }}
        .wiki-page code {{
            background: #f4f4f4;
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 0.9em;
        }}
        .wiki-page pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 1rem;
            border-radius: 4px;
            overflow-x: auto;
            margin-bottom: 1rem;
        }}
        .wiki-page pre code {{
            background: none;
            color: inherit;
        }}
        .wiki-link {{
            color: #3498db;
            text-decoration: none;
            border-bottom: 1px dashed;
        }}
        .wiki-link:hover {{
            color: #2980b9;
        }}
        .toc {{
            background: #ecf0f1;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 2rem;
        }}
        .toc h3 {{ margin-bottom: 1rem; }}
        .toc ul {{ list-style: none; }}
        .toc li {{ margin-bottom: 0.5rem; }}
        footer {{
            text-align: center;
            margin-top: 3rem;
            padding: 1rem;
            color: #7f8c8d;
        }}
    </style>
</head>
<body>
    <header>
        <h1>📚 知识库</h1>
        <p>导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        <p>共 {len(pages_html)} 个页面</p>
    </header>
    
    <main>
        {''.join(pages_html)}
    </main>
    
    <footer>
        <p>由 LLM-Wiki 生成</p>
    </footer>
</body>
</html>"""
        
        output_path.write_text(html_template, encoding="utf-8")
        print(f"✅ HTML已导出: {output_path}")
        return output_path
    
    def export_pdf(self, page_name: str, output_path: Optional[Path] = None) -> Path:
        """导出单个页面为PDF"""
        if not HAS_WEASYPRINT:
            raise ImportError("请安装 weasyprint: pip install weasyprint")
        
        # 查找页面
        page_path = self.wiki_dir / f"{page_name}.md"
        if not page_path.exists():
            raise FileNotFoundError(f"页面不存在: {page_name}")
        
        if output_path is None:
            output_path = self.wiki_dir / f"{page_name}.pdf"
        
        content = page_path.read_text(encoding="utf-8")
        html_content = self._convert_markdown_to_html(content)
        title = self._extract_title(content, page_name)
        
        # 构建完整HTML
        html_string = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.8;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 3rem 2rem;
        }}
        h1 {{ 
            color: #2c3e50; 
            border-bottom: 3px solid #3498db;
            padding-bottom: 0.5rem;
            margin-bottom: 2rem;
        }}
        h2 {{ color: #34495e; margin: 2rem 0 1rem; }}
        h3 {{ color: #7f8c8d; margin: 1.5rem 0 0.5rem; }}
        p {{ margin-bottom: 1rem; }}
        ul, ol {{ margin-left: 1.5rem; margin-bottom: 1rem; }}
        li {{ margin-bottom: 0.5rem; }}
        code {{
            background: #f4f4f4;
            padding: 0.2rem 0.4rem;
            border-radius: 3px;
            font-size: 0.9em;
        }}
        pre {{
            background: #2c3e50;
            color: #ecf0f1;
            padding: 1rem;
            border-radius: 4px;
            margin-bottom: 1rem;
        }}
        pre code {{ background: none; color: inherit; }}
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 1rem;
            margin: 1rem 0;
            color: #666;
        }}
        @page {{
            margin: 2cm;
        }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>"""
        
        HTML(string=html_string).write_pdf(str(output_path))
        print(f"✅ PDF已导出: {output_path}")
        return output_path
    
    def export_all_pdf(self, output_dir: Optional[Path] = None) -> list[Path]:
        """导出所有页面为PDF"""
        if not HAS_WEASYPRINT:
            raise ImportError("请安装 weasyprint: pip install weasyprint")
        
        if output_dir is None:
            output_dir = self.wiki_dir.parent / "pdf_exports"
        
        output_dir.mkdir(exist_ok=True)
        
        wiki_files = list(self.wiki_dir.glob("*.md"))
        exported = []
        
        for md_file in wiki_files:
            if md_file.name in ["index.md", "log.md"]:
                continue
            
            try:
                output_path = output_dir / f"{md_file.stem}.pdf"
                self.export_pdf(md_file.stem, output_path)
                exported.append(output_path)
            except Exception as e:
                print(f"⚠️ 导出失败 {md_file.name}: {e}")
        
        print(f"\n✅ 共导出 {len(exported)} 个PDF文件到: {output_dir}")
        return exported
    
    def _convert_markdown_to_html(self, content: str) -> str:
        """将Markdown转换为HTML"""
        # 移除frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                content = parts[2].strip()
        
        lines = content.split("\n")
        html_parts = []
        in_code_block = False
        code_content = []
        code_lang = ""
        
        for line in lines:
            # 代码块
            if line.startswith("```"):
                if not in_code_block:
                    in_code_block = True
                    code_lang = line[3:].strip()
                    code_content = []
                else:
                    # 结束代码块
                    in_code_block = False
                    code_html = "<pre><code"
                    if code_lang:
                        code_html += f' class="language-{code_lang}"'
                    code_html += f">"
                    code_html += self._escape_html("\n".join(code_content))
                    code_html += "</code></pre>"
                    html_parts.append(code_html)
                continue
            
            if in_code_block:
                code_content.append(line)
                continue
            
            # 标题
            if line.startswith("#### "):
                html_parts.append(f"<h4>{self._process_inline(line[5:])}</h4>")
            elif line.startswith("### "):
                html_parts.append(f"<h3>{self._process_inline(line[4:])}</h3>")
            elif line.startswith("## "):
                html_parts.append(f"<h2>{self._process_inline(line[3:])}</h2>")
            elif line.startswith("# "):
                html_parts.append(f"<h1>{self._process_inline(line[2:])}</h1>")
            # 列表
            elif line.startswith("- ") or line.startswith("* "):
                html_parts.append(f"<li>{self._process_inline(line[2:])}</li>")
            elif line.startswith("  - ") or line.startswith("  * "):
                html_parts.append(f"<li class='nested'>{self._process_inline(line[4:])}</li>")
            elif re.match(r'^\d+\. ', line):
                num = re.match(r'^(\d+)\. (.*)', line)
                if num:
                    html_parts.append(f"<li>{self._process_inline(num.group(2))}</li>")
            # 分隔线
            elif line.strip() == "---" or line.strip() == "***":
                html_parts.append("<hr>")
            # 空行
            elif line.strip() == "":
                html_parts.append("")
            # 普通段落
            else:
                html_parts.append(f"<p>{self._process_inline(line)}</p>")
        
        html = "\n".join(html_parts)
        
        # 包装连续列表项
        html = re.sub(r'(<li>.*?</li>\n?)+', lambda m: f"<ul>{m.group()}</ul>", html)
        
        # 清理空段落
        html = re.sub(r'<p>\s*</p>', '', html)
        
        return html
    
    def _process_inline(self, text: str) -> str:
        """处理行内格式"""
        # 转义HTML
        text = self._escape_html(text)
        
        # 粗体 **text**
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        
        # 斜体 *text*
        text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
        
        # 行内代码 `code`
        text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
        
        # Wiki链接 [[链接]]
        text = re.sub(r'\[\[(.+?)\]\]', r'<span class="wiki-link">\1</span>', text)
        
        # Markdown链接 [text](url)
        text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
        
        return text
    
    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符"""
        return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;"))
    
    def _extract_title(self, content: str, default: str) -> str:
        """提取页面标题"""
        lines = content.split("\n")
        for line in lines:
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()
        return default


def main():
    """命令行入口"""
    import argparse
    parser = argparse.ArgumentParser(description="导出知识库")
    parser.add_argument("--format", choices=["html", "pdf", "all"], default="html",
                       help="导出格式")
    parser.add_argument("--page", help="导出单个页面（PDF模式）")
    parser.add_argument("--output", help="输出路径")
    args = parser.parse_args()
    
    exporter = WikiExporter()
    
    if args.format == "html":
        exporter.export_html(Path(args.output) if args.output else None)
    elif args.format == "pdf":
        if not args.page:
            print("⚠️ PDF模式需要指定 --page 参数")
            return
        exporter.export_pdf(args.page, Path(args.output) if args.output else None)
    elif args.format == "all":
        exporter.export_html()
        exporter.export_all_pdf()


if __name__ == "__main__":
    main()
