# ingest.py - 文档导入模块
# 支持 PDF / Markdown / TXT 解析，统一转为Markdown格式

import re
from pathlib import Path
from datetime import datetime
from typing import Optional

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

from .config import RAW_DIR, SUPPORTED_RAW_EXTENSIONS


class DocumentIngester:
    """文档摄取器：将各种格式转换为统一Markdown格式"""
    
    def __init__(self, raw_dir: Path = RAW_DIR):
        self.raw_dir = Path(raw_dir)
        self.ingested_files = []  # 记录已摄取的文件
    
    def ingest_all(self) -> list[dict]:
        """扫描并摄取所有支持的文档"""
        results = []
        
        for ext in SUPPORTED_RAW_EXTENSIONS:
            for file_path in self.raw_dir.glob(f"*{ext}"):
                if file_path.is_file() and not file_path.name.startswith("."):
                    result = self.ingest_file(file_path)
                    if result:
                        results.append(result)
        
        return results
    
    def ingest_file(self, file_path: Path) -> Optional[dict]:
        """摄取单个文件"""
        ext = file_path.suffix.lower()
        
        try:
            if ext == ".pdf":
                content = self._parse_pdf(file_path)
            elif ext in [".md", ".markdown"]:
                content = self._parse_markdown(file_path)
            elif ext == ".txt":
                content = self._parse_txt(file_path)
            else:
                return None
            
            # 生成目标文件路径（统一转为.md）
            output_path = self.raw_dir / f"{file_path.stem}.md"
            
            # 添加YAML frontmatter
            markdown_content = self._add_frontmatter(
                content, 
                source=file_path.name,
                file_type=ext[1:]
            )
            
            # 保存到raw目录
            output_path.write_text(markdown_content, encoding="utf-8")
            
            # 记录结果
            result = {
                "source": file_path,
                "output": output_path,
                "size": len(content),
                "success": True
            }
            self.ingested_files.append(result)
            
            # 如果原文件不是.md，删除原文件
            if ext != ".md":
                file_path.unlink()
            
            return result
            
        except Exception as e:
            return {
                "source": file_path,
                "error": str(e),
                "success": False
            }
    
    def _parse_pdf(self, file_path: Path) -> str:
        """解析PDF文件"""
        text_parts = []
        
        # 优先使用 pdfplumber（表格支持更好）
        if HAS_PDFPLUMBER:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
        elif HAS_PYPDF:
            reader = PdfReader(file_path)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        else:
            raise ImportError("请安装 pdfplumber 或 pypdf 来解析PDF文件")
        
        return "\n\n".join(text_parts)
    
    def _parse_markdown(self, file_path: Path) -> str:
        """解析Markdown文件"""
        return file_path.read_text(encoding="utf-8")
    
    def _parse_txt(self, file_path: Path) -> str:
        """解析TXT文件"""
        return file_path.read_text(encoding="utf-8")
    
    def _add_frontmatter(self, content: str, **metadata) -> str:
        """为文档添加YAML frontmatter"""
        frontmatter = {
            "source": metadata.get("source", "unknown"),
            "type": metadata.get("file_type", "unknown"),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "ingested": datetime.now().isoformat(),
        }
        
        # 构建YAML字符串
        yaml_str = "---\n"
        for key, value in frontmatter.items():
            yaml_str += f"{key}: {value}\n"
        yaml_str += "---\n\n"
        
        return yaml_str + content
    
    def get_stats(self) -> dict:
        """获取摄取统计信息"""
        return {
            "total": len(self.ingested_files),
            "successful": sum(1 for f in self.ingested_files if f.get("success")),
            "failed": sum(1 for f in self.ingested_files if not f.get("success")),
            "total_chars": sum(f.get("size", 0) for f in self.ingested_files),
        }


def main():
    """命令行入口"""
    print("📥 开始摄取文档...")
    
    ingester = DocumentIngester()
    results = ingester.ingest_all()
    
    if results:
        print(f"✅ 成功处理 {len(results)} 个文件:\n")
        for r in results:
            if r.get("success"):
                print(f"  • {r['output'].name} ({r['size']} 字符)")
    else:
        print("⚠️ 未找到任何支持的文档")
        print(f"   请将文档放入: {RAW_DIR}")
    
    stats = ingester.get_stats()
    print(f"\n📊 统计: 共 {stats['successful']} 个成功, {stats['failed']} 个失败")


if __name__ == "__main__":
    main()
