# LLM-Wiki 配置文件
# Karpathy风格长上下文知识库系统

import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# ==================== 路径配置 ====================
RAW_DIR = PROJECT_ROOT / "raw"           # 原始文档目录
WIKI_DIR = PROJECT_ROOT / "wiki"         # 编译后的知识库目录
SRC_DIR = PROJECT_ROOT / "src"           # 源代码目录

# 确保目录存在
RAW_DIR.mkdir(exist_ok=True)
WIKI_DIR.mkdir(exist_ok=True)

# ==================== LLM API配置 ====================
# 支持 DeepSeek / Kimi / 通义千问（兼容OpenAI接口）

LLM_PROVIDER = "deepseek"  # 可选: deepseek / kimi / qwen / openai

LLM_CONFIG = {
    # DeepSeek 配置
    "deepseek": {
        "api_key": os.getenv("DEEPSEEK_API_KEY", "sk-6db9b406f4354e3ebd1299e666a2cafe"),
        "base_url": "https://api.deepseek.com",
        "model": "deepseek-chat",
        "max_tokens": 8192,
        "temperature": 0.7,
    },
    # Kimi 配置
    "kimi": {
        "api_key": os.getenv("KIMI_API_KEY", ""),
        "base_url": "https://api.moonshot.cn/v1",
        "model": "moonshot-v1-128k",
        "max_tokens": 8192,
        "temperature": 0.7,
    },
    # 通义千问配置
    "qwen": {
        "api_key": os.getenv("QWEN_API_KEY", ""),
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model": "qwen-max",
        "max_tokens": 8192,
        "temperature": 0.7,
    },
    # OpenAI 配置
    "openai": {
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
        "max_tokens": 8192,
        "temperature": 0.7,
    },
}

# ==================== LLM参数默认值 ====================
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 8192
DEFAULT_SYSTEM_PROMPT = """你是一个专业的知识库管理员，帮助用户整理和编译知识库。
你的任务是：
1. 提取文档中的关键实体和概念
2. 为每个实体创建结构化的Markdown页面
3. 建立实体之间的双向链接关系
4. 生成清晰的摘要和索引

请保持内容准确、结构清晰、链接有效。"""

# ==================== 编译配置 ====================
COMPILE_CONFIG = {
    "chunk_separator": "\n\n---\n\n",  # 文档块分隔符
    "max_raw_size": 100_000,            # 单个raw文档最大字符数
    "enable_incremental": True,         # 启用增量编译
    "link_style": "wiki",              # wiki风格链接 [[页面名]]
}

# ==================== 支持的文件类型 ====================
SUPPORTED_RAW_EXTENSIONS = [".pdf", ".md", ".txt", ".markdown"]

# ==================== 导出配置 ====================
EXPORT_CONFIG = {
    "html_template": "default",        # HTML模板
    "pdf_dpi": 150,                     # PDF图片质量
}
