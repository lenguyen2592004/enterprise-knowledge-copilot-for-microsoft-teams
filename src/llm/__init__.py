"""LLM client implementations."""
from abc import ABC, abstractmethod
from typing import Optional

from langchain_openai import ChatOpenAI
from langchain_core.language_models import BaseChatModel

from src.config import settings


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""
    
    @abstractmethod
    def get_model(self) -> BaseChatModel:
        """Return configured LangChain chat model."""
        pass


class OpenAIClient(BaseLLMClient):
    """OpenAI GPT client."""
    
    def get_model(self) -> BaseChatModel:
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured")
        
        return ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
        )


class GroqClient(BaseLLMClient):
    """Groq client (free tier available)."""
    
    def get_model(self) -> BaseChatModel:
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not configured")
        
        return ChatOpenAI(
            model=settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY,
            base_url="https://api.groq.com/openai/v1",
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
        )


class OllamaClient(BaseLLMClient):
    """Local Ollama client (completely free, requires local setup)."""
    
    def get_model(self) -> BaseChatModel:
        try:
            from langchain_community.chat_models import ChatOllama
        except ImportError:
            raise ImportError("Install ollama: pip install ollama")
        
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=settings.TEMPERATURE,
        )


def get_llm_client() -> BaseLLMClient:
    """Factory function to get appropriate LLM client."""
    provider = settings.LLM_PROVIDER.lower()
    
    if provider == "openai":
        return OpenAIClient()
    elif provider == "groq":
        return GroqClient()
    elif provider == "ollama":
        return OllamaClient()
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


def get_llm_model() -> BaseChatModel:
    """Convenience function to get configured LLM model."""
    return get_llm_client().get_model()
