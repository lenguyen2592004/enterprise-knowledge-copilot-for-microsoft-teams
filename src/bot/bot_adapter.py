"""Bot adapter for Microsoft Teams simulation and web interface."""
import logging
from typing import Dict, Any

from src.config import settings
from src.rag.engine import get_rag_engine

logger = logging.getLogger(__name__)


class BotAdapter:
    """Adapter for bot interactions - works with Teams, web, or CLI."""
    
    def __init__(self):
        self.rag_engine = get_rag_engine()
    
    async def process_message(self, text: str, user_id: str = "anonymous", 
                             conversation_id: str = "default") -> Dict[str, Any]:
        """Process incoming message and return response.
        
        Args:
            text: User message
            user_id: Unique user identifier
            conversation_id: Conversation thread ID
            
        Returns:
            Response dict with answer, sources, and metadata
        """
        logger.info(f"Processing message from {user_id}: {text[:100]}...")
        
        # Process through RAG
        result = self.rag_engine.query(text)
        
        # Format response
        response = {
            "type": "message",
            "text": result["answer"],
            "attachments": self._format_sources(result.get("sources", [])),
            "metadata": {
                "user_id": user_id,
                "conversation_id": conversation_id,
                "sources_count": len(result.get("sources", [])),
            }
        }
        
        return response
    
    def _format_sources(self, sources: list) -> list:
        """Format source documents for display."""
        if not sources:
            return []
        
        attachments = []
        for i, source in enumerate(sources[:3], 1):  # Max 3 sources
            attachments.append({
                "type": "Source",
                "title": f"Source {i}: {source.get('source', 'Unknown')}",
                "text": source.get("content", "")[:150] + "...",
                "page": source.get("page", "N/A"),
            })
        
        return attachments
    
    async def handle_command(self, command: str, args: list = None) -> Dict[str, Any]:
        """Handle special commands.
        
        Commands:
            /help - Show help
            /reset - Clear conversation memory
            /stats - Show engine stats
        """
        args = args or []
        
        if command == "/help":
            return {
                "type": "message",
                "text": (
                    "🤖 **Enterprise Knowledge Copilot**\n\n"
                    "Commands:\n"
                    "• `/help` - Show this help\n"
                    "• `/reset` - Clear conversation history\n"
                    "• `/stats` - Show engine statistics\n\n"
                    "Just ask me anything about company documents!"
                )
            }
        
        elif command == "/reset":
            self.rag_engine.clear_memory()
            return {
                "type": "message",
                "text": "✅ Conversation history cleared. Starting fresh!"
            }
        
        elif command == "/stats":
            stats = self.rag_engine.get_stats()
            return {
                "type": "message",
                "text": (
                    "📊 **Engine Statistics**\n\n"
                    f"• LLM: {stats['llm_provider']} ({stats['llm_model']})\n"
                    f"• Embeddings: {stats['embedding_provider']}\n"
                    f"• Vector Store: {stats['vector_store']}\n"
                    f"• Chunk Size: {stats['chunk_size']}\n"
                    f"• Top-K Retrieval: {stats['top_k']}"
                )
            }
        
        else:
            return {
                "type": "message",
                "text": f"Unknown command: `{command}`. Type `/help` for available commands."
            }


# Singleton
_bot_adapter = None


def get_bot_adapter() -> BotAdapter:
    """Get bot adapter instance."""
    global _bot_adapter
    if _bot_adapter is None:
        _bot_adapter = BotAdapter()
    return _bot_adapter
