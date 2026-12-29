from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    PROJECT_NAME: str = "Agentic AI RAG Assistant"
    ENVIRONMENT: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # offline (rule-based, no API key) | openai | azure_openai
    LLM_PROVIDER: str = "offline"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_API_VERSION: str = "2024-10-21"

    # Passages below this cosine similarity are dropped, so off-topic questions get no context.
    MIN_SIMILARITY: float = 0.3

    METRICS_LOG_FILE: str = "./data/eval_metrics.json"


settings = Settings()
