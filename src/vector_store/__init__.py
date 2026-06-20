"""Vector store implementations."""
import os
from abc import ABC, abstractmethod
from typing import List, Optional

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import VectorStore

from src.config import settings


class BaseVectorStore(ABC):
    """Abstract base class for vector stores."""
    
    @abstractmethod
    def add_documents(self, documents: List[Document]) -> None:
        """Add documents to vector store."""
        pass
    
    @abstractmethod
    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        """Search for similar documents."""
        pass
    
    @abstractmethod
    def get_retriever(self, search_kwargs: Optional[dict] = None):
        """Get LangChain retriever."""
        pass


class ChromaVectorStore(BaseVectorStore):
    """ChromaDB vector store implementation."""
    
    def __init__(self, embeddings: Embeddings, persist_dir: Optional[str] = None):
        self.embeddings = embeddings
        self.persist_dir = persist_dir or settings.CHROMA_PERSIST_DIR
        self._store = None
        
        os.makedirs(self.persist_dir, exist_ok=True)
    
    @property
    def store(self):
        """Lazy initialization of Chroma store."""
        if self._store is None:
            try:
                from langchain_chroma import Chroma
            except ImportError:
                raise ImportError("Install: pip install langchain-chroma")
            
            self._store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
            )
        return self._store
    
    def add_documents(self, documents: List[Document]) -> None:
        self.store.add_documents(documents)
    
    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        return self.store.similarity_search(query, k=k)
    
    def get_retriever(self, search_kwargs: Optional[dict] = None):
        kwargs = search_kwargs or {"k": settings.TOP_K_RETRIEVAL}
        return self.store.as_retriever(search_kwargs=kwargs)


class FAISSVectorStore(BaseVectorStore):
    """FAISS vector store implementation."""
    
    def __init__(self, embeddings: Embeddings, index_path: Optional[str] = None):
        self.embeddings = embeddings
        self.index_path = index_path or settings.FAISS_INDEX_PATH
        self._store = None
        
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
    
    @property
    def store(self):
        """Lazy initialization of FAISS store."""
        if self._store is None:
            try:
                from langchain_community.vectorstores import FAISS
            except ImportError:
                raise ImportError("Install: pip install faiss-cpu")
            
            if os.path.exists(f"{self.index_path}/index.faiss"):
                self._store = FAISS.load_local(
                    self.index_path,
                    self.embeddings,
                    allow_dangerous_deserialization=True,
                )
            else:
                self._store = None
        return self._store
    
    def add_documents(self, documents: List[Document]) -> None:
        try:
            from langchain_community.vectorstores import FAISS
        except ImportError:
            raise ImportError("Install: pip install faiss-cpu")
        
        if self.store is None:
            self._store = FAISS.from_documents(documents, self.embeddings)
        else:
            self.store.add_documents(documents)
        
        self.store.save_local(self.index_path)
    
    def similarity_search(self, query: str, k: int = 5) -> List[Document]:
        if self.store is None:
            return []
        return self.store.similarity_search(query, k=k)
    
    def get_retriever(self, search_kwargs: Optional[dict] = None):
        kwargs = search_kwargs or {"k": settings.TOP_K_RETRIEVAL}
        if self.store is None:
            raise ValueError("FAISS store is empty. Add documents first.")
        return self.store.as_retriever(search_kwargs=kwargs)


def get_vector_store(embeddings: Embeddings) -> BaseVectorStore:
    """Factory function to get appropriate vector store."""
    store_type = settings.VECTOR_STORE_TYPE.lower()
    
    if store_type == "chroma":
        return ChromaVectorStore(embeddings)
    elif store_type == "faiss":
        return FAISSVectorStore(embeddings)
    else:
        raise ValueError(f"Unknown vector store type: {store_type}")
