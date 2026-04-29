# main.py - LLM-Wiki 主入口
# 提供简化的命令行接口

import sys


def main():
    """主入口"""
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "ingest":
        from src.ingest import main as ingest_main
        ingest_main()
    
    elif command == "compile":
        from src.compile import WikiCompiler
        print("🚀 开始编译知识库...\n")
        compiler = WikiCompiler()
        result = compiler.compile_all(force="--force" in sys.argv)
        if result["status"] == "success":
            print(f"\n✨ 完成！创建了 {result['pages_created']} 个wiki页面")
        else:
            print(f"\n⚠️ {result.get('message', '未知错误')}")
    
    elif command == "query":
        from src.query import WikiQuerier
        question_parts = []
        for arg in sys.argv[2:]:
            if arg.startswith("--provider"):
                continue
            question_parts.append(arg)
        question = " ".join(question_parts) if question_parts else None
        
        querier = WikiQuerier()
        querier.load_knowledge_base()
        
        if question:
            print("⏳ 思考中...\n")
            answer = querier.query(question)
            print(f"💡 回答:\n\n{answer}")
        else:
            querier.interactive_mode()
    
    elif command == "lint":
        from src.lint import main as lint_main
        lint_main()
    
    elif command in ["export", "html"]:
        from src.export import main as export_main
        sys.argv = [sys.argv[0]] + ["--format", "html"]
        export_main()
    
    elif command == "pdf":
        from src.export import main as export_main
        if len(sys.argv) >= 3:
            sys.argv = [sys.argv[0], "--format", "pdf", "--page", sys.argv[2]]
        else:
            print("用法: python main.py pdf <页面名>")
            sys.exit(1)
        export_main()
    
    elif command in ["help", "--help", "-h"]:
        print_help()
    
    else:
        print(f"未知命令: {command}")
        print_help()
        sys.exit(1)


def print_help():
    """打印帮助信息"""
    print("""
LLM-Wiki - Karpathy风格长上下文知识库

用法: python main.py <命令> [参数]

命令:
  ingest              导入文档（PDF/MD/TXT → Markdown）
  compile [--force]   编译知识库（调用LLM提取实体、建立链接）
  query [问题]        问答查询（不指定问题进入交互模式）
  lint                健康检查（检测死链、孤立页面等）
  export              导出为HTML
  pdf <页面名>        导出单个页面为PDF
  help                显示此帮助信息

示例:
  python main.py ingest
  python main.py compile
  python main.py query "什么是机器学习"
  python main.py query  # 进入交互模式
  python main.py lint
  python main.py export
  python main.py pdf "机器学习"

完整文档请查看 README.md
""")
    

if __name__ == "__main__":
    main()
