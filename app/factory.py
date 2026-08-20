from app.config import get_settings
from app.llm.providers import create_provider
from app.services import QAService

def create_qa_service():
    settings = get_settings()
    provider = create_provider(settings)
    return QAService(
    provider,
    settings.llm_model,
    settings.llm_max_retries,
)
