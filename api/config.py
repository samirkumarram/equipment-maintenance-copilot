from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Equipment Maintenance Copilot"
    app_env: str = "development"
    log_level: str = "INFO"

    database_url: str

    ollama_base_url: str = "http://localhost:11434"
    chat_model: str = "qwen3.5:2b"
    embed_model: str = "nomic-embed-text"

    cmms_base_url: str = "http://localhost:8001"

    n8n_webhook_url: str = "http://localhost:5678/webhook/maintenance-events"
    n8n_webhook_secret: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
