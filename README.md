# LLM-Wiki

> Karpathy风格长上下文知识库 - 不用RAG，让AI直接读完整知识库

## 理念

传统RAG需要分块、检索、拼接，繁琐且效果不稳定。

**LLM-Wiki** 采用更简单的方式：
> 把所有知识直接塞进上下文窗口，让LLM自己理解和检索。

适合：
- 知识库体量不大（<100万字）
- 需要深度理解而非关键词检索
- 追求简洁，不想维护复杂的RAG pipeline

## 快速开始

### 1. 安装

```bash
pip install -r requirements.txt
```

### 2. 配置API Key

```bash
# 选择一个服务商
export DEEPSEEK_API_KEY="your-key"
# 或
export KIMI_API_KEY="your-key"
# 或
export QWEN_API_KEY="your-key"
```

### 3. 放入文档

将PDF/MD/TXT文档放入 `raw/` 目录

### 4. 运行流水线

```bash
# 一键运行全部
python -m src.ingest    # 导入文档
python -m src.compile   # 编译知识库
python -m src.lint      # 健康检查
```

### 5. 开始问答

```bash
python -m src.query "你的问题"
```

## 项目结构

```
LLM-Wiki/
├── src/
│   ├── ingest.py     # 📥 文档导入（PDF/MD/TXT → Markdown）
│   ├── compile.py    # 🔨 核心：调用LLM编译知识库
│   ├── query.py      # 🔍 问答：基于完整知识库回答
│   ├── lint.py       # ✅ 健康检查：死链/孤立页面检测
│   ├── export.py     # 📤 导出：HTML/PDF
│   └── config.py     # ⚙️ 配置
├── raw/              # 📁 原始文档
├── wiki/             # 📚 编译后的知识库
├── CLAUDE.md         # 🤖 AI助手指南
└── README.md
```

## 核心模块

### compile.py - 知识库编译器

调用长上下文LLM，将原始文档编译为结构化wiki：
- 提取关键实体和概念
- 生成独立Markdown页面
- 建立 [[双向链接]]
- 自动更新索引

### query.py - 知识库问答

- 加载完整wiki知识库
- 将知识库 + 问题一起发给LLM
- 回答包含 [[wiki链接]] 溯源
- 支持多轮对话

## 使用示例

### 交互式问答

```bash
$ python -m src.query

❓ 问题: 什么是机器学习？

💡 回答:
机器学习是...

相关页面: [[深度学习]], [[神经网络]], [[监督学习]]

---

❓ 问题: 它和深度学习有什么区别？

💡 回答:
...
```

### 导出为HTML

```bash
python -m src.export --format html
# 生成 wiki_export.html
```

## 配置说明

编辑 `src/config.py`：

```python
# 选择LLM提供商
LLM_PROVIDER = "deepseek"  # deepseek / kimi / qwen / openai

# 模型参数
LLM_CONFIG = {
    "deepseek": {
        "model": "deepseek-chat",
        "max_tokens": 8192,
        "temperature": 0.7,
    }
}
```

## 局限性

- **上下文窗口限制**：超过模型限制会截断
- **成本考虑**：长上下文API费用较高
- **实时性**：新增文档需要重新编译

## 适用场景

✅ 小型知识库（<10万字）
✅ 需要深度理解的任务
✅ 追求简单直接的方案
❌ 超大规模知识库
❌ 需要精确关键词检索

## License

MIT
