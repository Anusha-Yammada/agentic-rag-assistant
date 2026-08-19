import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.router import api_router
from app.services.ingestion import ingestion_service

def load_initial_sample_documents():
    """Auto-populates vector store with synthetic sample documents on application startup."""
    sample_dir = os.path.join(os.path.dirname(__file__), "..", "sample_docs")
    if os.path.exists(sample_dir):
        for fname in os.listdir(sample_dir):
            fpath = os.path.join(sample_dir, fname)
            if os.path.isfile(fpath):
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        content = f.read()
                    ingestion_service.ingest_document(
                        filename=fname,
                        content=content,
                        mime_type="application/json" if fname.endswith(".json") else "text/plain"
                    )
                except Exception as e:
                    print(f"Error loading sample doc {fname}: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load sample docs
    load_initial_sample_documents()
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Production-style Agentic AI RAG Assistant with LangGraph, tool calling, source citations, and evaluation logging.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs_url": "/docs",
        "api_v1": "/api/v1"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
