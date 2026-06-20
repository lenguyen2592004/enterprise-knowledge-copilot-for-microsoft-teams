"""Application configuration."""
import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App
    APP_NAME: str = "Enterprise Knowledge Copilot"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    # LLM Configuration
    LLM_PROVIDER: str = "openai"  # openai, groq, ollama
    
    # OpenAI
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    
    # Groq
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.1-70b-versatile"
    
    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama2"
    
    # Embeddings
    EMBEDDING_PROVIDER: str = "openai"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    SENTENCE_TRANSFORMER_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Vector Store
    VECTOR_STORE_TYPE: str = "chroma"  # chroma, faiss
    CHROMA_PERSIST_DIR: str = "./data/vector_db/chroma"
    FAISS_INDEX_PATH: str = "./data/vector_db/faiss"
    
    # RAG Configuration
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RETRIEVAL: int = 5
    TEMPERATURE: float = 0.3
    MAX_TOKENS: int = 4096
    
    # Bot
    BOT_APP_ID: str = "enterprise-copilot-bot"
    BOT_APP_PASSWORD: Optional[str] = None
    PORT: int = 3978
    
    # Data
    DATA_DIR: str = "./data/raw"
    PROCESSED_DIR: str = "./data/processed"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
