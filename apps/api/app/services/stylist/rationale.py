import logging

from app.integrations.llm.base import LLMProvider, OutfitDict, OutfitItemDict
from app.integrations.llm.fallback import fallback_rationale
from app.services.assembly.engine import AssembledOutfit

logger = logging.getLogger(__name__)


def _to_plain_dict(outfit: AssembledOutfit) -> OutfitDict:
    """Plain-data view of an outfit — the only thing the LLM ever sees.
    No SQLAlchemy objects, no fields beyond what's needed to write a
    sentence about it."""
    items: list[OutfitItemDict] = [
        {
            "slot": p.category.slot,
            "title": p.title,
            "primary_color_name": p.primary_color_name,
            "price_inr": p.price_inr,
        }
        for p in outfit.items
    ]
    return {
        "items": items,
        "total_price_inr": outfit.total_price_inr,
        "score_breakdown": {
            k: v for k, v in outfit.breakdown.items() if k != "overall"
        },
    }


async def generate_rationales(
    outfits: list[AssembledOutfit], *, occasion: str, provider: LLMProvider | None
) -> tuple[list[str], bool]:
    """Returns (rationales, llm_used), same order as outfits. Never raises."""
    plain = [_to_plain_dict(o) for o in outfits]

    if provider is None:
        return [fallback_rationale(occasion=occasion, outfit=o) for o in plain], False

    try:
        rationales = await provider.generate_rationales(occasion=occasion, outfits=plain)
        return rationales, True
    except Exception:
        logger.warning("LLM rationale generation failed, using fallback", exc_info=True)
        return [fallback_rationale(occasion=occasion, outfit=o) for o in plain], False
