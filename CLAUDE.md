# CLAUDE.md - AI助手指南
# 告诉AI如何操作这个知识库

## 项目概述

这是一个 **Karpathy风格的长上下文知识库系统**。
核心思想：不使用RAG，让LLM直接阅读完整的知识库内容进行问答。

```
LLM-Wiki/
├── src/           # 源代码
│   ├── ingest.py  # 文档导入
│   ├── compile.py # 知识库编译
│   ├── query.py   # 问答查询
│   ├── lint.py    # 健康检查
│   ├── export.py  # 导出功能
│   └── config.py  # 配置
├── raw/           # 原始文档（放入PDF/MD/TXT）
├── wiki/          # 编译后的知识库
└── ...
```

## 工作流程

### 1. 导入文档（ingest）
```bash
python -m src.ingest
```
- 将 raw/ 目录下的 PDF/MD/TXT 文件转为统一 Markdown
- 添加 YAML frontmatter 元数据
- 支持增量：只处理新增文件

### 2. 编译知识库（compile）
```bash
python -m src.compile
# 或强制重新编译
python -m src.compile --force
```
- 读取所有 raw/*.md 文件
- 调用 LLM 提取实体、建立双向链接
- 生成 wiki/*.md 页面
- 自动更新 index.md 和 log.md

### 3. 问答查询（query）
```bash
# 单次查询
python -m src.query "你的问题"

# 交互模式
python -m src.query
```
- 加载完整知识库
- 将知识库 + 问题一起发给 LLM
- 支持多轮对话追踪上下文

### 4. 健康检查（lint）
```bash
python -m src.lint
```
检查：
- [[死链]] - 链接到不存在的页面
- 孤立页面 - 没有被任何页面链接
- 缺少 frontmatter
- 内容过少或格式问题

### 5. 导出（export）
```bash
# 导出全部为HTML
python -m src.export --format html

# 导出单个页面为PDF
python -m src.export --format pdf --page "页面名"

# 导出所有页面为PDF
python -m src.export --format all
```

## Wiki页面格式

```markdown
---
title: 实体名称
tags: 标签1, 标签2
date: 2024-01-01
related: 相关实体1, 相关实体2
confidence: high
---

# 实体名称

## 摘要

简短说明...

## 详情

详细内容...

## 相关页面

- [[相关实体1]]
- [[相关实体2]]
```

## Wiki链接规范

- 使用 `[[页面名]]` 格式创建链接
- 链接会自动解析为对应页面
- 避免链接到不存在的页面（lint会检测）

## 配置说明

编辑 `src/config.py`：
- `LLM_PROVIDER`: 选择 "deepseek" / "kimi" / "qwen" / "openai"
- 设置对应的 API Key 环境变量
- 调整 temperature、max_tokens 等参数

## 环境变量

```bash
# DeepSeek
export DEEPSEEK_API_KEY="your-key"

# Kimi
export KIMI_API_KEY="your-key"

# 通义千问
export QWEN_API_KEY="your-key"

# OpenAI
export OPENAI_API_KEY="your-key"
```

## 注意事项

1. **长上下文限制**：不同模型有不同上下文窗口，超出会被截断
2. **增量编译**：启用后只处理新增/修改的文档
3. **定期检查**：定期运行 lint 保持链接健康
4. **备份**：重要内容做好版本控制

## 扩展建议

- 添加更多导入格式支持（如 docx、epub）
- 实现双向链接的实时预览
- 添加搜索功能
- 支持多人协作编辑
