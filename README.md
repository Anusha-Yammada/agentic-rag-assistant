# Agentic RAG Assistant

A LangGraph agent that answers questions for staff at a fictional clinic. It chooses between searching policy documents and looking up open appointment slots, then cites the passages it used. All documents and schedules are synthetic; there is no patient data.

FastAPI and Python on the backend, React and TypeScript on the frontend. It runs locally with no API key.

## How it works

```mermaid
graph LR
    UI[React UI] --> API[FastAPI]
    API --> Agent[agent node: chat model]
    Agent -->|tool call| Tools[tools node]
    Tools --> Agent
    Agent -->|no tool call| Answer[Answer, sources, trace]
    Tools --- KB[(Chroma: policy documents)]
    Tools --- Schedule[(Synthetic schedule)]
```

- **Agent loop:** a compiled LangGraph `StateGraph` with a `ToolNode`. The model can call tools more than once, and the loop stops after 8 graph steps.
- **Memory:** a LangGraph checkpointer keeps each session's messages separate. It is in memory, so a restart clears it.
- **Retrieval:** documents are split by section and embedded locally with all-MiniLM-L6-v2 in Chroma. Passages under 0.3 cosine similarity are dropped, so the agent can say it found nothing.
- **Trace:** every answer shows which nodes ran, how long each took, and which model replied.

## Models

`LLM_PROVIDER` selects the model:

| Value | What runs |
|---|---|
| `offline` (default) | A rule-based stand-in, not a language model. It picks a tool by keyword and quotes the best-matching sentences. |
| `openai` | OpenAI chat model with tool calling |
| `azure_openai` | Azure OpenAI deployment with tool calling |

The graph, tools and retrieval are the same in every mode. The tests cover offline mode and a scripted tool-calling model. They do not call OpenAI or Azure.

## Retrieval results

`python -m evaluation.run_eval` scores retrieval on 26 hand-written questions over 5 documents. A hit must be the right file and contain the expected phrase.

| Measure | Result |
|---|---|
| Recall@1 (20 answerable questions) | 0.85 |
| Recall@3 | 0.90 |
| Mean reciprocal rank | 0.875 |
| Unanswerable questions refused | 5 of 6 |

This is a small set, so treat it as a regression check rather than a benchmark. Known misses:

- "How do I get a copy of my chart?" finds nothing, because the documents say "medical records". Hybrid search or query rewriting would be the next thing to try.
- "Does the clinic have free parking?" is not in the documents, but still retrieves an unrelated passage at 0.36.

## Run it

Backend, from `backend/` with Python 3.11 or later:

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8000
```

The first start downloads the embedding model (about 80 MB).

Frontend, from `frontend/`:

```bash
npm ci
npm run dev                   # http://localhost:3000
```

Or run both with `docker compose up --build`.

Tests, from `backend/`: `python -m pytest`

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/v1/chat` | Ask a question; returns the answer, sources and trace |
| `GET` | `/api/v1/documents` | List indexed documents |
| `POST` | `/api/v1/documents/upload` | Index a UTF-8 text, Markdown or JSON file |
| `POST` | `/api/v1/documents/text` | Index pasted text |
| `DELETE` | `/api/v1/documents/{id}` | Remove a document |
| `GET` | `/api/v1/evaluation/metrics` | Latency, tool use and failure counts |

## Not included

There is no sign-in, and uploaded documents are visible to every user. Add authentication, per-user document access and persistent storage before using it with real data.

## License

MIT. Created by [Anusha Yammada](https://github.com/Anusha-Yammada).
