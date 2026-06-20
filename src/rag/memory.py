"""Memory management for conversations."""
from typing import List, Optional

from langchain.memory import ConversationBufferMemory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage


class ConversationMemory:
    """Wrapper for conversation memory management."""
    
    def __init__(self, max_messages: int = 10):
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
        )
        self.max_messages = max_messages
    
    def add_user_message(self, message: str) -> None:
        """Add user message to memory."""
        self.memory.chat_memory.add_user_message(message)
        self._trim_if_needed()
    
    def add_ai_message(self, message: str) -> None:
        """Add AI response to memory."""
        self.memory.chat_memory.add_ai_message(message)
        self._trim_if_needed()
    
    def get_history(self) -> List[BaseMessage]:
        """Get conversation history."""
        return self.memory.chat_memory.messages
    
    def clear(self) -> None:
        """Clear all memory."""
        self.memory.clear()
    
    def _trim_if_needed(self) -> None:
        """Trim old messages if exceeding limit."""
        messages = self.memory.chat_memory.messages
        if len(messages) > self.max_messages * 2:  # *2 for user+ai pairs
            # Keep only recent messages
            self.memory.chat_memory.messages = messages[-self.max_messages * 2:]
