# raw/ 目录说明

此目录用于存放**原始文档**，系统会自动处理其中的文件。

## 支持的格式

- 📄 PDF (.pdf)
- 📝 Markdown (.md, .markdown)
- 📃 纯文本 (.txt)

## 使用方法

1. 将原始文档放入此目录
2. 运行 `python -m src.ingest` 进行文档摄取
3. 文档会被转换为统一的Markdown格式（添加YAML元数据）
4. 运行 `python -m src.compile` 编译知识库

## 示例

```
raw/
├── 机器学习入门.pdf      # PDF文档
├── Python教程.md         # Markdown文档
└── 笔记.txt             # 纯文本文档
```

## 注意事项

- 放入文档后，系统会处理并转换为.md格式保存回此目录
- 建议：先整理好文档再放入，避免频繁重新编译
- 重要文档建议做好备份
