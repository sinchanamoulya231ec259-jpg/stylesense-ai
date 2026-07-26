from app.core.config import get_settings
from app.integrations.llm.base import LLMProvider
from app.integrations.llm.openai_provider import OpenAIProvider


def get_llm_provider() -> LLMProvider | None:
    """None means "no AI configured" — callers must use the fallback path,
    never fail the request."""
    settings = get_settings()
    if not settings.openai_api_key:
        return None
    return OpenAIProvider(api_key=settings.openai_api_key, model=settings.openai_model)
