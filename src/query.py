# query.py - 知识库问答模块
# 基于完整知识库进行问答，支持多轮对话

import re
from pathlib import Path
from typing import Optional

from openai import OpenAI

from .config import (
    LLM_CONFIG, LLM_PROVIDER, DEFAULT_SYSTEM_PROMPT,
    WIKI_DIR
)


class WikiQuerier:
    """知识库问答器"""
    
    def __init__(self, provider: str = LLM_PROVIDER):
        self.provider = provider
        self.config = LLM_CONFIG.get(provider, LLM_CONFIG["deepseek"])
        
        if not self.config.get("api_key"):
            raise ValueError(f"请设置 {provider.upper()}_API_KEY 环境变量")
        
        self.client = OpenAI(
            api_key=self.config["api_key"],
            base_url=self.config["base_url"]
        )
        
        self.wiki_dir = Path(WIKI_DIR)
        self.conversation_history = []
        self.knowledge_base = ""
    
    def load_knowledge_base(self) -> None:
        """加载知识库内容"""
        wiki_files = list(self.wiki_dir.glob("*.md"))
        
        if not wiki_files:
            print("⚠️ 知识库为空，请先运行编译")
            return
        
        contents = []
        for f in wiki_files:
            if f.name in ["index.md", "log.md"]:
                continue
            content = f.read_text(encoding="utf-8")
            # 移除YAML frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    content = parts[2].strip()
            contents.append(content)
        
        self.knowledge_base = "\n\n---\n\n".join(contents)
        print(f"📚 已加载 {len(wiki_files)} 个知识库页面")
    
    def query(self, question: str, show_sources: bool = True) -> str:
        """查询知识库"""
        if not self.knowledge_base:
            self.load_knowledge_base()
        
        if not self.knowledge_base:
            return "❌ 知识库为空，请先运行编译"
        
        # 构建查询Prompt
        query_prompt = self._build_query_prompt(question)
        
        # 添加对话历史
        messages = [
            {"role": "system", "content": DEFAULT_SYSTEM_PROMPT},
        ]
        
        # 添加最近几轮对话
        for h in self.conversation_history[-6:]:
            messages.append(h)
        
        messages.append({"role": "user", "content": query_prompt})
        
        # 调用LLM
        response = self.client.chat.completions.create(
            model=self.config["model"],
            messages=messages,
            temperature=self.config.get("temperature", 0.7),
            max_tokens=self.config.get("max_tokens", 4096),
        )
        
        answer = response.choices[0].message.content
        
        # 保存对话历史
        self.conversation_history.append(
            {"role": "user", "content": question}
        )
        self.conversation_history.append(
            {"role": "assistant", "content": answer}
        )
        
        return answer
    
    def _build_query_prompt(self, question: str) -> str:
        """构建查询Prompt"""
        return f"""## 知识库内容

{self.knowledge_base[:80000]}

---

## 用户问题

{question}

---

## 回答要求

1. 基于知识库内容回答，引用相关页面时使用 [[页面名]] 格式
2. 如果知识库中没有相关信息，明确说明"根据当前知识库，没有找到相关信息"
3. 回答要准确、简洁，有条理
4. 在回答末尾，可以列出相关的 [[wiki链接]] 供用户深入了解

请基于以上知识库回答："""
    
    def interactive_mode(self) -> None:
        """交互式问答模式"""
        self.load_knowledge_base()
        
        print("\n" + "="*50)
        print("🔍 知识库问答模式")
        print("="*50)
        print("输入问题进行查询，输入 'quit' 或 'exit' 退出")
        print("输入 'clear' 清空对话历史")
        print("="*50 + "\n")
        
        while True:
            try:
                question = input("❓ 问题: ").strip()
                
                if question.lower() in ["quit", "exit", "q"]:
                    print("\n👋 再见！")
                    break
                
                if question.lower() == "clear":
                    self.conversation_history = []
                    print("✅ 对话历史已清空\n")
                    continue
                
                if not question:
                    continue
                
                print("\n⏳ 思考中...\n")
                
                answer = self.query(question)
                
                print(f"💡 回答:\n\n{answer}\n")
                print("-"*50 + "\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 再见！")
                break
    
    def clear_history(self) -> None:
        """清空对话历史"""
        self.conversation_history = []


def main():
    """命令行入口"""
    import argparse
    parser = argparse.ArgumentParser(description="查询知识库")
    parser.add_argument("question", nargs="?", help="要查询的问题")
    parser.add_argument("--provider", default=LLM_PROVIDER, help="LLM提供商")
    args = parser.parse_args()
    
    querier = WikiQuerier(provider=args.provider)
    
    if args.question:
        querier.load_knowledge_base()
        print("⏳ 思考中...\n")
        answer = querier.query(args.question)
        print(f"💡 回答:\n\n{answer}")
    else:
        querier.interactive_mode()


if __name__ == "__main__":
    main()
