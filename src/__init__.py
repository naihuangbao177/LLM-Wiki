# src/__init__.py
# LLM-Wiki 核心模块

from .config import *
from .ingest import DocumentIngester
from .compile import WikiCompiler
from .query import WikiQuerier
from .lint import WikiLinter
# WikiExporter 需要WeasyPrint，Windows可能缺依赖，延迟导入
WikiExporter = None

__all__ = [
    "DocumentIngester",
    "WikiCompiler", 
    "WikiQuerier",
    "WikiLinter",
    "WikiExporter",
]
