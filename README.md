# Agentic AI RAG Assistant (`agentic-rag-assistant`)

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.32-orange.svg)](https://langchain-ai.github.io/langgraph)
[![React](https://img.shields.io/badge/React-18-61dafb.svg)](https://reactjs.org)
[![Docker](https://img.shields.io/badge/Docker-Supported-2496ed.svg)](https://www.docker.com/)

A production-grade, full-stack portfolio application demonstrating **Agentic AI Workflow Orchestration**, dynamic tool routing with **LangGraph**, retrieval-augmented generation (RAG), source citations, and real-time evaluation tracking.

Designed for 100% offline, zero-cost local execution (via deterministic synthetic LLM & embeddings) with seamless optional support for **OpenAI** (`gpt-4o-mini`) and **Ollama**.

---

## Architecture Diagram

```mermaid
graph TD
    Client[React + TypeScript Frontend UI] -->|HTTP REST| API[FastAPI Backend]
    API --> Ingest[Document Ingestion Service]
    API --> Graph[LangGraph Agent Orchestrator]
    
    Ingest --> TextSplitter[LangChain Text Splitter]
    TextSplitter --> Embed[Embeddings Generator]
    Embed --> VectorDB[(Vector Store - Chroma / FAISS)]
    
    Graph --> Router{Router Node}
    
    Router -->|RAG Knowledge Needed| DocTool[Document Search Tool]
    Router -->|System Status Needed| BizTool[Mock Business API Tool]
    Router -->|Direct Query| Synthesizer[Synthesis Node]
    
    DocTool --> VectorDB
    BizTool --> MockAPI[Enterprise Status & SLA API]
    
    DocTool --> Synthesizer
    BizTool --> Synthesizer
    
    Synthesizer --> EvalLogger[Evaluation & Metrics Logger]
    EvalLogger --> Client
```

---

## Core Features

- **LangGraph Agent Workflow**: Dynamic state-graph routing across specialized nodes (`router_node`, `execute_tools_node`, `generate_answer_node`, `log_evaluation_node`).
- **Dual Custom Tools**:
  1. `search_knowledge_base`: Semantic vector similarity search over uploaded documents with cosine confidence scoring.
  2. `lookup_business_status`: External enterprise status & SLA policy lookup API.
- **Document Processing Pipeline**: Parses `.txt`, `.md`, `.json`, and `.pdf` files into overlapping chunks with structural metadata.
- **Verifiable Source Attribution**: Attaches clickable source badges to responses with matching document chunks and confidence percentages.
- **Evaluation & Observability Dashboard**: Tracks end-to-end graph latency, retrieval precision scores, tool usage distribution, and error logs.
- **Glassmorphic React UI**: Modern dark theme with live thinking steps, source side drawer, document uploader, and telemetry metrics.
- **Zero-Cloud Dependency**: Runs 100% locally out-of-the-box without requiring paid API keys or company cloud subscriptions.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend Framework** | Python 3.12, FastAPI, Pydantic v2 |
| **Agent Orchestration** | LangGraph, LangChain Core |
| **Vector Store** | ChromaDB / In-Memory Similarity Store |
| **Frontend UI** | React 18, TypeScript, Vite, Lucide Icons, Vanilla CSS |
| **Containerization** | Docker, Docker Compose, Nginx |
| **Testing** | Pytest, FastAPI TestClient |

---

## Project Structure

```
agentic-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── api/v1/          # REST API Router & Endpoints (Chat, Docs, Health, Eval)
│   │   ├── core/            # App Configuration & Settings
│   │   ├── db/              # Vector Store Manager & Embeddings
│   │   ├── services/        # Ingestion, Mock Business API, Evaluation Logging
│   │   ├── agent/           # LangGraph State, Tools, Router & Synthesis Graph
│   │   └── main.py          # FastAPI Application Entrypoint
│   ├── sample_docs/         # Pre-loaded Synthetic Knowledge Documents
│   ├── tests/               # Pytest Suite (Ingestion, Graph, Vector Store, API)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Chat, Documents, Evaluation Dashboard Components
│   │   ├── services/        # Frontend REST API Client
│   │   ├── types/           # TypeScript Data Schemas
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Quickstart Guide

### Option 1: Running with Docker Compose (Recommended)

```bash
# Clone repository
git clone https://github.com/Anusha-Yammada/agentic-rag-assistant.git
cd agentic-rag-assistant

# Launch containers
docker-compose up --build
```
- **Frontend UI**: `http://localhost:3000`
- **FastAPI Docs**: `http://localhost:8000/docs`

---

### Option 2: Running Locally (Manual Setup)

#### 1. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend Setup
```bash
cd frontend

# Install node packages
npm install

# Start Vite development server
npm run dev
```

---

## API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/health` | Service health status & active LLM provider |
| `POST` | `/api/v1/chat` | Send query to LangGraph agent (returns answer, sources & steps) |
| `GET` | `/api/v1/documents` | List indexed vector documents and chunk statistics |
| `POST` | `/api/v1/documents/upload` | Upload & chunk new text/PDF/JSON document into vector index |
| `DELETE` | `/api/v1/documents/{doc_id}` | Remove document chunks from vector index |
| `GET` | `/api/v1/evaluation/metrics` | Fetch aggregated evaluation metrics & execution logs |

---

## Design Decisions & Tradeoffs

1. **Why LangGraph over basic chains?**  
   Traditional LangChain sequential chains lack explicit control flow loops, dynamic branching, and step-by-step state inspection. LangGraph provides transparent state transitions (`router` -> `tools` -> `synthesis` -> `evaluation`) allowing full visibility during interview demonstrations.

2. **Synthetic LLM Fallback Mode**  
   To ensure portfolio reviewers and CI pipelines can run the project instantly without registering paid cloud API keys or leaking credentials, the application defaults to a deterministic synthetic LLM & vector embedding provider. When an `OPENAI_API_KEY` is provided in `.env`, it seamlessly upgrades to real OpenAI models.

3. **In-Memory & Chroma Vector Architecture**  
   Using a lightweight local vector store minimizes external deployment complexity while preserving full cosine similarity search, metadata filtering, and citation attribution.

---

## Application Screenshots

> *Placeholder: Add screenshots of Chat View with thinking steps, Knowledge Base Uploader, and Evaluation Dashboard here.*

---

## License
MIT License. Created by [Anusha Yammada](https://github.com/Anusha-Yammada).
