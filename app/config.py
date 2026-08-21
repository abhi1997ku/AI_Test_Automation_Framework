from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # ============================================================
    # General LLM configuration
    # ============================================================

    llm_provider: str = "openai"
    llm_model: str = "gpt-5-mini"
    llm_fallback_model: str = "gpt-5-nano"

    # ============================================================
    # Ollama
    # ============================================================

    ollama_model: str = "qwen3:1.7b"

    # ============================================================
    # OpenAI
    # ============================================================

    openai_api_key: str | None = None

    # ============================================================
    # Azure OpenAI
    # ============================================================

    azure_openai_endpoint: str | None = None
    azure_openai_api_key: str | None = None
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_deployment: str | None = None

    # ============================================================
    # Anthropic
    # ============================================================

    anthropic_api_key: str | None = None

    # ============================================================
    # Gemini
    # ============================================================

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.6-flash"

    # ============================================================
    # Runtime
    # ============================================================

    llm_max_retries: int = 2

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()