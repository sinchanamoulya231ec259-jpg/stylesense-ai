import logging

from app.integrations.llm.base import LLMProvider
from app.integrations.llm.fallback import fallback_parse
from app.schemas.style import ALLOWED_OCCASIONS, LLMParsedBrief

logger = logging.getLogger(__name__)


async def parse_style_brief(
    prompt: str, provider: LLMProvider | None
) -> tuple[LLMParsedBrief, bool]:
    """Returns (brief, llm_used). Never raises — a bad or absent LLM call
    always degrades to the deterministic parser rather than failing the
    request."""
    if provider is None:
        return fallback_parse(prompt), False

    try:
        brief = await provider.parse_prompt(prompt)
    except Exception:
        logger.warning("LLM prompt parsing failed, using fallback", exc_info=True)
        return fallback_parse(prompt), False

    if brief.occasion not in ALLOWED_OCCASIONS:
        brief.occasion = "casual"
        if "occasion" not in brief.missing_fields:
            brief.missing_fields.append("occasion")

    return brief, True
