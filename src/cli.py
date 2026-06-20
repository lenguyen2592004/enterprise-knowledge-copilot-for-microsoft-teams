"""CLI interface for Enterprise Knowledge Copilot."""
import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import settings
from src.rag.engine import get_rag_engine
from src.document_loaders import load_documents

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def print_banner():
    """Print CLI banner."""
    print("""
╔══════════════════════════════════════════════════════════╗
║     🤖 Enterprise Knowledge Copilot - CLI Mode           ║
║                                                          ║
║  Commands:                                               ║
║    /help    - Show help                                  ║
║    /reset   - Clear conversation                         ║
║    /stats   - Show engine stats                          ║
║    /load    - Load documents from directory              ║
║    /quit    - Exit                                       ║
║                                                          ║
║  Type your question to chat with the copilot.             ║
╚══════════════════════════════════════════════════════════╝
    """)


def main():
    """Main CLI loop."""
    parser = argparse.ArgumentParser(description="Enterprise Knowledge Copilot")
    parser.add_argument("--load", "-l", help="Load documents from directory")
    parser.add_argument("--query", "-q", help="Single query mode")
    args = parser.parse_args()
    
    # Initialize engine
    print("Initializing RAG engine...")
    engine = get_rag_engine()
    
    # Load documents if specified
    if args.load:
        print(f"Loading documents from {args.load}...")
        documents = load_documents(args.load)
        engine.index_documents(documents)
        print(f"✅ Loaded {len(documents)} documents")
    
    # Single query mode
    if args.query:
        result = engine.query(args.query)
        print(f"\n🤖 Answer: {result['answer']}\n")
        if result.get('sources'):
            print("📚 Sources:")
            for source in result['sources']:
                print(f"  - {source['source']} (Page {source['page']})")
        return
    
    # Interactive mode
    print_banner()
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith("/"):
                parts = user_input.split()
                command = parts[0].lower()
                
                if command == "/quit":
                    print("Goodbye! 👋")
                    break
                
                elif command == "/help":
                    print_banner()
                
                elif command == "/reset":
                    engine.clear_memory()
                    print("✅ Conversation cleared")
                
                elif command == "/stats":
                    stats = engine.get_stats()
                    print("\n📊 Engine Statistics:")
                    for key, value in stats.items():
                        print(f"  {key}: {value}")
                
                elif command == "/load":
                    if len(parts) < 2:
                        print("Usage: /load <directory>")
                        continue
                    
                    dir_path = parts[1]
                    print(f"Loading documents from {dir_path}...")
                    documents = load_documents(dir_path)
                    engine.index_documents(documents)
                    print(f"✅ Loaded {len(documents)} documents")
                
                else:
                    print(f"Unknown command: {command}")
                
                continue
            
            # Process query
            print("\n🤖 Copilot: ", end="", flush=True)
            result = engine.query(user_input)
            print(result['answer'])
            
            # Show sources
            if result.get('sources'):
                print("\n📚 Sources:")
                for source in result['sources']:
                    print(f"  - {source['source']} (Page {source['page']})")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
