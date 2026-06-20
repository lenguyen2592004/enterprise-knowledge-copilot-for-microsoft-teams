"""RAG Engine - Core retrieval and generation pipeline."""
import logging
from typing import List, Optional, Dict, Any

from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter

from src.config import settings
from src.llm import get_llm_model
from src.embeddings import get_embeddings
from src.vector_store import get_vector_store

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# RAG Prompt Template
RAG_PROMPT_TEMPLATE = """You are an Enterprise Knowledge Assistant. Your role is to help employees find information from company documents.

Use the following retrieved context to answer the question. If you don't know the answer based on the context, say "I don't have enough information to answer that." Don't make up information.

Context from documents:
{context}

Question: {question}

Guidelines:
- Be concise and professional
- Cite document sources when possible
- If the question is unclear, ask for clarification
- If no relevant context is found, say so clearly

Answer:"""

RAG_PROMPT = PromptTemplate(
    template=RAG_PROMPT_TEMPLATE,
    input_variables=["context", "question"]
)


class RAGEngine:
    """Main RAG engine for enterprise knowledge discovery."""
    
    def __init__(self):
        self.llm = get_llm_model()
        self.embeddings = get_embeddings()
        self.vector_store = get_vector_store(self.embeddings)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer",
        )
        self._chain = None
        logger.info("RAG Engine initialized")
    
    def process_documents(self, documents: List[Document]) -> List[Document]:
        """Split documents into chunks."""
        logger.info(f"Processing {len(documents)} documents")
        chunks = self.text_splitter.split_documents(documents)
        logger.info(f"Created {len(chunks)} chunks")
        return chunks
    
    def index_documents(self, documents: List[Document]) -> None:
        """Index documents into vector store."""
        chunks = self.process_documents(documents)
        self.vector_store.add_documents(chunks)
        logger.info(f"Indexed {len(chunks)} chunks")
    
    @property
    def chain(self):
        """Lazy initialization of conversational chain."""
        if self._chain is None:
            self._chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.vector_store.get_retriever(),
                memory=self.memory,
                combine_docs_chain_kwargs={"prompt": RAG_PROMPT},
                return_source_documents=True,
                verbose=settings.DEBUG,
            )
        return self._chain
    
    def query(self, question: str) -> Dict[str, Any]:
        """Process a user query through RAG pipeline.
        
        Returns:
            Dict with 'answer', 'source_documents', 'chat_history'
        """
        logger.info(f"Processing query: {question[:100]}...")
        
        result = self.chain.invoke({"question": question})
        
        # Format source documents for display
        sources = []
        for doc in result.get("source_documents", []):
            source = {
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "source": doc.metadata.get("source", "Unknown"),
                "page": doc.metadata.get("page", "N/A"),
            }
            sources.append(source)
        
        return {
            "answer": result["answer"],
            "sources": sources,
            "chat_history": result.get("chat_history", []),
        }
    
    def clear_memory(self) -> None:
        """Clear conversation memory."""
        self.memory.clear()
        logger.info("Conversation memory cleared")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get engine statistics."""
        return {
            "llm_provider": settings.LLM_PROVIDER,
            "llm_model": settings.OPENAI_MODEL if settings.LLM_PROVIDER == "openai" else settings.GROQ_MODEL,
            "embedding_provider": settings.EMBEDDING_PROVIDER,
            "vector_store": settings.VECTOR_STORE_TYPE,
            "chunk_size": settings.CHUNK_SIZE,
            "chunk_overlap": settings.CHUNK_OVERLAP,
            "top_k": settings.TOP_K_RETRIEVAL,
        }


# Singleton instance
_rag_engine: Optional[RAGEngine] = None


def get_rag_engine() -> RAGEngine:
    """Get or create RAG engine singleton."""
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine()
    return _rag_engine
