"""Embedding implementations."""
from abc import ABC, abstractmethod

from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings

from src.config import settings


class BaseEmbeddingClient(ABC):
    """Abstract base class for embedding clients."""
    
    @abstractmethod
    def get_embeddings(self) -> Embeddings:
        """Return configured LangChain embeddings."""
        pass


class OpenAIEmbeddingClient(BaseEmbeddingClient):
    """OpenAI embedding client."""
    
    def get_embeddings(self) -> Embeddings:
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured")
        
        return OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY,
        )


class LocalEmbeddingClient(BaseEmbeddingClient):
    """Local sentence-transformers (free, no API key)."""
    
    def get_embeddings(self) -> Embeddings:
        try:
            from langchain_community.embeddings import HuggingFaceEmbeddings
        except ImportError:
            raise ImportError("Install: pip install sentence-transformers")
        
        return HuggingFaceEmbeddings(
            model_name=settings.SENTENCE_TRANSFORMER_MODEL,
        )


def get_embedding_client() -> BaseEmbeddingClient:
    """Factory function to get appropriate embedding client."""
    provider = settings.EMBEDDING_PROVIDER.lower()
    
    if provider == "openai":
        return OpenAIEmbeddingClient()
    elif provider in ["local", "sentence-transformers", "huggingface"]:
        return LocalEmbeddingClient()
    else:
        raise ValueError(f"Unknown embedding provider: {provider}")


def get_embeddings() -> Embeddings:
    """Convenience function to get configured embeddings."""
    return get_embedding_client().get_embeddings()
