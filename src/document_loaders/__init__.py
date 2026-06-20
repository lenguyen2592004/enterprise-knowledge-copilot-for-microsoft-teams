"""Document loaders for various file types."""
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from langchain_core.documents import Document

from src.config import settings


class BaseDocumentLoader(ABC):
    """Abstract base class for document loaders."""
    
    @abstractmethod
    def load(self, file_path: str) -> List[Document]:
        """Load documents from file."""
        pass
    
    def supports(self, file_path: str) -> bool:
        """Check if loader supports this file type."""
        return True


class PDFLoader(BaseDocumentLoader):
    """PDF document loader."""
    
    def load(self, file_path: str) -> List[Document]:
        try:
            from langchain_community.document_loaders import PyPDFLoader
        except ImportError:
            raise ImportError("Install: pip install pypdf")
        
        loader = PyPDFLoader(file_path)
        return loader.load()
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith('.pdf')


class TextLoader(BaseDocumentLoader):
    """Text/Markdown document loader."""
    
    def load(self, file_path: str) -> List[Document]:
        try:
            from langchain_community.document_loaders import TextLoader
        except ImportError:
            raise ImportError("Install: pip install langchain-community")
        
        loader = TextLoader(file_path, encoding='utf-8')
        return loader.load()
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith(('.txt', '.md', '.markdown'))


class WordLoader(BaseDocumentLoader):
    """Word document loader."""
    
    def load(self, file_path: str) -> List[Document]:
        try:
            from langchain_community.document_loaders import Docx2txtLoader
        except ImportError:
            raise ImportError("Install: pip install python-docx")
        
        loader = Docx2txtLoader(file_path)
        return loader.load()
    
    def supports(self, file_path: str) -> bool:
        return file_path.lower().endswith('.docx')


class WebLoader(BaseDocumentLoader):
    """Web page loader."""
    
    def load(self, url: str) -> List[Document]:
        try:
            from langchain_community.document_loaders import WebBaseLoader
        except ImportError:
            raise ImportError("Install: pip install beautifulsoup4 requests")
        
        loader = WebBaseLoader(url)
        return loader.load()
    
    def supports(self, file_path: str) -> bool:
        return file_path.startswith(('http://', 'https://'))


class DocumentLoaderFactory:
    """Factory for document loaders."""
    
    LOADERS = [
        PDFLoader(),
        WordLoader(),
        TextLoader(),
        WebLoader(),
    ]
    
    @classmethod
    def get_loader(cls, file_path: str) -> BaseDocumentLoader:
        """Get appropriate loader for file path."""
        for loader in cls.LOADERS:
            if loader.supports(file_path):
                return loader
        
        # Default to text loader
        return TextLoader()
    
    @classmethod
    def load_file(cls, file_path: str) -> List[Document]:
        """Load a single file."""
        loader = cls.get_loader(file_path)
        return loader.load(file_path)
    
    @classmethod
    def load_directory(cls, directory: str) -> List[Document]:
        """Load all supported files from directory."""
        documents = []
        dir_path = Path(directory)
        
        for file_path in dir_path.rglob('*'):
            if file_path.is_file():
                try:
                    docs = cls.load_file(str(file_path))
                    documents.extend(docs)
                    print(f"Loaded: {file_path}")
                except Exception as e:
                    print(f"Error loading {file_path}: {e}")
        
        return documents


def load_documents(source: str) -> List[Document]:
    """Load documents from file or directory."""
    if os.path.isdir(source):
        return DocumentLoaderFactory.load_directory(source)
    else:
        return DocumentLoaderFactory.load_file(source)
