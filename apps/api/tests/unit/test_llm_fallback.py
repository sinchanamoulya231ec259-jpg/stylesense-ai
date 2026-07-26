import pytest

from app.schemas.style import LLMParsedBrief
from app.services.intent.parser import parse_style_brief
from app.services.stylist.rationale import generate_rationales


class RaisingProvider:
    """Simulates a live LLM call failing (timeout, API error, malformed
    response) — not the "no key configured" case, which is a different
    code path (provider is None)."""

    async def parse_prompt(self, prompt: str) -> LLMParsedBrief:
        raise RuntimeError("simulated OpenAI outage")

    async def generate_rationales(self, *, occasion: str, outfits: list) -> list[str]:  # type: ignore[type-arg]
        raise RuntimeError("simulated OpenAI outage")


@pytest.mark.asyncio
async def test_parse_falls_back_when_llm_raises() -> None:
    brief, llm_used = await parse_style_brief(
        "wedding outfit under 5000", RaisingProvider()
    )
    assert llm_used is False
    assert brief.occasion == "wedding"
    assert brief.budget_max == 5000


@pytest.mark.asyncio
async def test_rationale_falls_back_when_llm_raises() -> None:
    from app.services.assembly.engine import AssembledOutfit

    class FakeProduct:
        def __init__(self, slot: str, title: str, color: str, price: int) -> None:
            self.category = type("C", (), {"slot": slot})()
            self.title = title
            self.primary_color_name = color
            self.price_inr = price

    items = [
        FakeProduct("top", "Test Shirt", "Navy", 1000),
        FakeProduct("bottom", "Test Trouser", "Charcoal", 1500),
    ]
    outfit = AssembledOutfit(
        items,  # type: ignore[arg-type]
        {"occasion": 1.0, "color": 0.8, "budget": 1.0, "formality": 0.9, "overall": 0.9},
    )

    rationales, llm_used = await generate_rationales(
        [outfit], occasion="office", provider=RaisingProvider()
    )
    assert llm_used is False
    assert len(rationales) == 1
    assert "Navy" in rationales[0] or "Charcoal" in rationales[0]
