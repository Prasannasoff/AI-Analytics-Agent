
import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AI Analytics Engine"
    APP_ENV: str = "development"
    DATABASE_URL: str
    GROQ_API_KEY: str
    GROQ_MODEL: str

    LANGSMITH_OTEL_ENABLED: bool = False
    LANGSMITH_TRACING: bool = False
    LANGSMITH_ENDPOINT: str = "https://aws.api.smith.langchain.com"
    LANGSMITH_API_KEY: str | None = None
    LANGSMITH_AGENT_ID: str | None = None
    LANGSMITH_AGENT_ENVIRONMENT: str | None = None

    # Short-term conversation memory limits (None = unbounded)
    MEMORY_MAX_HISTORY_TURNS: int = 20
    MEMORY_MAX_STORED_ROWS: int | None = None
    MEMORY_INDEX_WINDOW_TURNS: int | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


def configure_langsmith_env(app_settings: Settings) -> None:
    """Propagate LangSmith settings from .env into os.environ for SDK auto-discovery."""
    env_vars = {
        "LANGSMITH_TRACING": str(app_settings.LANGSMITH_TRACING).lower(),
        "LANGSMITH_OTEL_ENABLED": str(app_settings.LANGSMITH_OTEL_ENABLED).lower(),
        "LANGSMITH_ENDPOINT": app_settings.LANGSMITH_ENDPOINT,
        "LANGSMITH_API_KEY": app_settings.LANGSMITH_API_KEY,
        "LANGSMITH_AGENT_ID": app_settings.LANGSMITH_AGENT_ID,
        "LANGSMITH_AGENT_ENVIRONMENT": app_settings.LANGSMITH_AGENT_ENVIRONMENT,
    }
    for key, value in env_vars.items():
        if value is not None:
            os.environ.setdefault(key, value)


settings = Settings()
configure_langsmith_env(settings)
