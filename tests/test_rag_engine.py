"""Tests for RAG engine."""
import pytest
from unittest.mock import Mock, patch

from src.rag.engine import RAGEngine


class TestRAGEngine:
    """Test cases for RAG engine."""
    
    @pytest.fixture
    def mock_llm(self):
        """Mock LLM for testing."""
        return Mock()
    
    @pytest.fixture
    def mock_embeddings(self):
        """Mock embeddings for testing."""
        return Mock()
    
    @pytest.fixture
    def mock_vector_store(self):
        """Mock vector store for testing."""
        store = Mock()
        store.get_retriever.return_value = Mock()
        return store
    
    def test_engine_initialization(self, mock_llm, mock_embeddings, mock_vector_store):
        """Test RAG engine can be initialized."""
        with patch('src.rag.engine.get_llm_model', return_value=mock_llm), \
             patch('src.rag.engine.get_embeddings', return_value=mock_embeddings), \
             patch('src.rag.engine.get_vector_store', return_value=mock_vector_store):
            
            engine = RAGEngine()
            assert engine.llm == mock_llm
            assert engine.embeddings == mock_embeddings
    
    def test_process_documents(self, mock_llm, mock_embeddings, mock_vector_store):
        """Test document processing."""
        from langchain_core.documents import Document
        
        with patch('src.rag.engine.get_llm_model', return_value=mock_llm), \
             patch('src.rag.engine.get_embeddings', return_value=mock_embeddings), \
             patch('src.rag.engine.get_vector_store', return_value=mock_vector_store):
            
            engine = RAGEngine()
            documents = [
                Document(page_content="This is a test document." * 100, metadata={"source": "test.txt"}),
            ]
            
            chunks = engine.process_documents(documents)
            assert len(chunks) > 0
            assert all(isinstance(chunk, Document) for chunk in chunks)
    
    def test_query(self, mock_llm, mock_embeddings, mock_vector_store):
        """Test query processing."""
        with patch('src.rag.engine.get_llm_model', return_value=mock_llm), \
             patch('src.rag.engine.get_embeddings', return_value=mock_embeddings), \
             patch('src.rag.engine.get_vector_store', return_value=mock_vector_store):
            
            engine = RAGEngine()
            
            # Mock chain response
            mock_chain = Mock()
            mock_chain.invoke.return_value = {
                "answer": "Test answer",
                "source_documents": [],
            }
            engine._chain = mock_chain
            
            result = engine.query("What is the policy?")
            
            assert result["answer"] == "Test answer"
            assert "sources" in result
    
    def test_clear_memory(self, mock_llm, mock_embeddings, mock_vector_store):
        """Test memory clearing."""
        with patch('src.rag.engine.get_llm_model', return_value=mock_llm), \
             patch('src.rag.engine.get_embeddings', return_value=mock_embeddings), \
             patch('src.rag.engine.get_vector_store', return_value=mock_vector_store):
            
            engine = RAGEngine()
            engine.clear_memory()
            
            assert engine.memory.buffer == []
    
    def test_get_stats(self, mock_llm, mock_embeddings, mock_vector_store):
        """Test stats retrieval."""
        with patch('src.rag.engine.get_llm_model', return_value=mock_llm), \
             patch('src.rag.engine.get_embeddings', return_value=mock_embeddings), \
             patch('src.rag.engine.get_vector_store', return_value=mock_vector_store):
            
            engine = RAGEngine()
            stats = engine.get_stats()
            
            assert "llm_provider" in stats
            assert "chunk_size" in stats
            assert "top_k" in stats


class TestDocumentLoaders:
    """Test document loaders."""
    
    def test_pdf_loader_supports(self):
        """Test PDF loader file support."""
        from src.document_loaders import PDFLoader
        
        loader = PDFLoader()
        assert loader.supports("document.pdf")
        assert loader.supports("document.PDF")
        assert not loader.supports("document.txt")
    
    def test_text_loader_supports(self):
        """Test text loader file support."""
        from src.document_loaders import TextLoader
        
        loader = TextLoader()
        assert loader.supports("document.txt")
        assert loader.supports("document.md")
        assert not loader.supports("document.pdf")
    
    def test_factory_gets_correct_loader(self):
        """Test loader factory returns correct loader."""
        from src.document_loaders import DocumentLoaderFactory
        
        pdf_loader = DocumentLoaderFactory.get_loader("test.pdf")
        assert isinstance(pdf_loader, PDFLoader)
        
        txt_loader = DocumentLoaderFactory.get_loader("test.txt")
        assert isinstance(txt_loader, TextLoader)


class TestLLMClients:
    """Test LLM client factory."""
    
    def test_openai_client(self):
        """Test OpenAI client creation."""
        from src.llm import OpenAIClient
        
        with patch('src.llm.settings') as mock_settings:
            mock_settings.OPENAI_API_KEY = "test-key"
            mock_settings.OPENAI_MODEL = "gpt-4"
            mock_settings.OPENAI_BASE_URL = "https://api.openai.com/v1"
            mock_settings.TEMPERATURE = 0.3
            mock_settings.MAX_TOKENS = 4096
            
            client = OpenAIClient()
            # Would need actual API key to test get_model
    
    def test_factory_returns_correct_client(self):
        """Test LLM factory returns correct client type."""
        from src.llm import get_llm_client, OpenAIClient, GroqClient
        
        with patch('src.llm.settings') as mock_settings:
            mock_settings.LLM_PROVIDER = "openai"
            client = get_llm_client()
            assert isinstance(client, OpenAIClient)
            
            mock_settings.LLM_PROVIDER = "groq"
            client = get_llm_client()
            assert isinstance(client, GroqClient)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
