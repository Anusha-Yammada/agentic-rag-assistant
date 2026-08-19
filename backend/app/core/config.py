import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Agentic AI RAG Assistant"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # LLM Settings
    LLM_PROVIDER: str = "synthetic"  # synthetic | openai | ollama
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Vector DB
    VECTOR_STORE_DIR: str = "./data/chroma_db"
    COLLECTION_NAME: str = "portfolio_documents"

    # Metrics
    ENABLE_EVALUATION_LOGS: bool = True
    METRICS_LOG_FILE: str = "./data/eval_metrics.json"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
