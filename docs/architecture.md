# Enterprise Knowledge Copilot - Architecture

## Overview

This project implements a **Retrieval-Augmented Generation (RAG)** assistant for enterprise knowledge discovery, using accessible alternatives to Azure/Microsoft services.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    USER INTERFACES                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  Streamlit  │  │  Bot        │  │  CLI / Terminal │  │
│  │  Web UI     │  │  Framework  │  │                 │  │
│  │  (Primary)  │  │  Emulator   │  │                 │  │
│  └──────┬──────┘  └──────┬──────┘  └────────┬────────┘  │
└─────────┼──────────────────┼──────────────────┼───────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             ▼
┌─────────────────────────────────────────────────────────┐
│              RAG ENGINE (Python + LangChain)            │
│                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌────────────┐ │
│  │   LLM       │    │  Vector DB  │    │  Document  │ │
│  │  (OpenAI/   │    │  (ChromaDB/ │    │  Loaders   │ │
│  │   Groq/     │    │   FAISS)    │    │  (PDF,TXT, │ │
│  │   Ollama)   │    │             │    │   DOCX)    │ │
│  └─────────────┘    └─────────────┘    └────────────┘ │
│                                                         │
│  ┌─────────────┐    ┌─────────────┐    ┌────────────┐ │
│  │  Embeddings │    │  Memory     │    │  Prompts   │ │
│  │  (OpenAI/   │    │  (Buffer)   │    │  (RAG QA)  │ │
│  │   Local)    │    │             │    │            │ │
│  └─────────────┘    └─────────────┘    └────────────┘ │
└─────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────┐
│              DATA SOURCES (Local / Sample)              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐│
│  │  Sample     │  │  User       │  │  Web Scraped    ││
│  │  Documents  │  │  Uploaded   │  │  (Optional)     ││
│  │  (Policies) │  │  (Drag&Drop)│  │                 ││
│  └─────────────┘  └─────────────┘  └─────────────────┘│
└─────────────────────────────────────────────────────────┘
```

## Component Details

### 1. LLM Layer (`src/llm/`)

| Provider | Model | Cost | Setup |
|----------|-------|------|-------|
| **OpenAI** | GPT-4o-mini | ~$0.15/1M tokens | API key |
| **Groq** | Llama 3.1 70B | Free tier (8k req/day) | API key |
| **Ollama** | Llama 2/3 | Free (local GPU) | Local install |

### 2. Vector Store (`src/vector_store/`)

| Store | Persistence | Best For |
|-------|-------------|----------|
| **ChromaDB** | Disk | Development, small datasets |
| **FAISS** | Disk/Memory | Large datasets, fast search |

### 3. Document Loaders (`src/document_loaders/`)

Supported formats:
- PDF (PyPDF)
- Word/Docx (python-docx)
- Text/Markdown (UTF-8)
- Web pages (URL)

### 4. RAG Engine (`src/rag/`)

Pipeline:
1. **Load**: Documents → LangChain Documents
2. **Split**: Recursive character text splitter
3. **Embed**: OpenAI or local embeddings
4. **Index**: Store in ChromaDB/FAISS
5. **Retrieve**: Similarity search + re-ranking
6. **Generate**: LLM with context + memory

## Data Flow

```
User Query → Bot Adapter → RAG Engine
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
                LLM Model   Vector DB   Memory
                    │           │           │
                    └───────────┴───────────┘
                                │
                                ▼
                          Response + Sources
                                │
                                ▼
                            User Interface
```

## Configuration Options

### Minimal Setup (OpenAI)
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
EMBEDDING_PROVIDER=openai
VECTOR_STORE_TYPE=chroma
```

### Free Setup (Groq + Local Embeddings)
```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-...
EMBEDDING_PROVIDER=local
VECTOR_STORE_TYPE=chroma
```

### Fully Local (Ollama)
```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama2
EMBEDDING_PROVIDER=local
VECTOR_STORE_TYPE=chroma
```

## Deployment Options

| Environment | Command | Access |
|-------------|---------|--------|
| Local | `streamlit run src/ui/streamlit_app.py` | http://localhost:8501 |
| Bot Emulator | `python src/bot/web_app.py` | http://localhost:3978 |
| CLI | `python -m src.cli` | Terminal |
| Docker | `docker-compose up` | Configurable |

## Comparison with JD Requirements

| JD Requirement | Our Implementation | Notes |
|--------------|-----------------|-------|
| Azure OpenAI | OpenAI/Groq API | Same capabilities, different provider |
| Microsoft Fabric | Local vector DB | ChromaDB/FAISS instead of OneLake |
| Azure Bot Service | Bot Framework SDK | Same SDK, local emulator |
| Microsoft Teams | Streamlit Web UI | Simulates chat interface |
| RAG Pipeline | LangChain | Industry standard framework |
| Security/Compliance | Local processing | Data stays on-premise |

## Future Enhancements

1. **Cloud Migration**: Replace local components with Azure/GCP equivalents
2. **Teams Integration**: Add actual Teams channel via Bot Framework
3. **Multi-modal**: Support images, audio, video
4. **Agent Capabilities**: Tool use, API integration
5. **MLOps**: Monitoring, evaluation, continuous improvement
