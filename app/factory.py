from app.config import get_settings
from app.llm.providers import create_provider
from app.services import QAService


def create_qa_service(
    provider_name: str | None = None,
    model_name: str | None = None,
):
    """
    Create QAService using the provider/model selected by the UI.

    If no provider/model is supplied, values from .env are used.
    """

    settings = get_settings()

    # ------------------------------------------------------------
    # Provider
    # ------------------------------------------------------------

    provider_name = (
        provider_name
        or settings.llm_provider
    ).strip().lower()

    # ------------------------------------------------------------
    # Model
    # ------------------------------------------------------------

    if model_name:
        model = model_name.strip()

    elif provider_name == "ollama":
        model = settings.ollama_model

    elif provider_name == "gemini":
        model = settings.gemini_model

    elif provider_name == "openai":
        model = settings.llm_model

    elif provider_name == "azure":
        model = (
            settings.azure_openai_deployment
            or settings.llm_model
        )

    elif provider_name == "anthropic":
        model = settings.llm_model

    elif provider_name == "demo":
        model = "demo"

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider_name}"
        )

    # ------------------------------------------------------------
    # Provider
    # ------------------------------------------------------------

    provider = create_provider(
        settings,
        provider_name=provider_name,
    )

    # ------------------------------------------------------------
    # QA Service
    # ------------------------------------------------------------

    return QAService(
        provider,
        model,
        settings.llm_max_retries,
    )