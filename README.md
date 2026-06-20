# Enterprise Knowledge Copilot

A Retrieval-Augmented Generation (RAG) assistant for enterprise knowledge discovery.

## 🎯 Overview

This project implements a RAG-based chatbot similar to the JD requirements, using **free/accessible alternatives** to Azure services:

| JD Requirement | Implementation |
|---------------|--------------|
| Azure OpenAI | OpenAI API / Groq (free tier) |
| Microsoft Fabric | Local vector DB (ChromaDB) + sample data |
| Azure Bot Service | Bot Framework Emulator + Web UI |
| Microsoft Teams | Simulated via Streamlit UI |
| RAG Pipeline | LangChain + ChromaDB + OpenAI Embeddings |

## 🏗️ Architecture

```
User (Streamlit/Emulator) → RAG Engine → LLM + Vector DB
                                    ↓
                              Document Store (Local)
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone repository
git clone <repo-url>
cd enterprise-knowledge-copilot

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 3. Run Application

```bash
# Option 1: Web UI (Streamlit)
streamlit run src/ui/streamlit_app.py

# Option 2: Bot Framework Emulator
# 1. Download Bot Framework Emulator
# 2. Run: python src/bot/web_app.py
# 3. Connect Emulator to http://localhost:3978/api/messages

# Option 3: CLI
python -m src.cli
```

## 📋 Prerequisites

| Requirement | Alternative | Free Tier |
|------------|-------------|-----------|
| OpenAI API Key | Required for GPT-4 | $5 credit for new accounts |
| Groq API Key | Alternative to OpenAI | Free tier available |
| Ollama | Local LLM (no API key) | Completely free |

## 🔧 Configuration

### Using OpenAI (Recommended for quality)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
```

### Using Groq (Free tier, fast)

```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-your-key-here
GROQ_MODEL=llama-3.1-70b-versatile
EMBEDDING_MODEL=text-embedding-3-small  # Still need OpenAI for embeddings
```

### Using Local LLM (100% free, requires GPU)

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama2
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

## 📚 Data Sources

Place your documents in `data/raw/`:
- PDF files (.pdf)
- Text files (.txt, .md)
- Word documents (.docx)

Or use the included sample data:
```bash
python scripts/load_sample_data.py
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_rag_engine.py -v
```

## 📖 Project Structure

```
enterprise-knowledge-copilot/
├── src/                    # Source code
│   ├── llm/               # LLM clients
│   ├── vector_store/      # Vector database
│   ├── document_loaders/  # Document processing
│   ├── rag/               # RAG pipeline
│   ├── bot/               # Bot framework
│   └── ui/                # User interfaces
├── data/                  # Data storage
├── notebooks/             # Jupyter notebooks
├── tests/                 # Unit tests
└── docs/                  # Documentation
```

## 🎓 Learning Resources

- [LangChain Documentation](https://python.langchain.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Bot Framework Documentation](https://docs.microsoft.com/en-us/azure/bot-service/)

## 📄 License

MIT License
