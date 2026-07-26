"""LLM provider interface.

Two responsibilities only, matching ADR 0002: parse free text into a
structured brief, and write rationale for already-assembled outfits. An
LLMProvider never selects or invents products — it only ever sees products
the recommendation engine already chose.
"""

from typing import Protocol, TypedDict

from app.schemas.style import LLMParsedBrief


class OutfitItemDict(TypedDict):
    slot: str
    title: str
    primary_color_name: str
    price_inr: int


class OutfitDict(TypedDict):
    """Plain-data view of an assembled outfit. Never a SQLAlchemy model.
    This is the only shape an LLMProvider ever sees."""

    items: list[OutfitItemDict]
    total_price_inr: int
    score_breakdown: dict[str, float]


class LLMProvider(Protocol):
    async def parse_prompt(self, prompt: str) -> LLMParsedBrief:
        """Parse free text into a structured brief. Raise on failure —
        callers are responsible for falling back, not this method."""
        ...

    async def generate_rationales(
        self,
        *,
        occasion: str,
        outfits: list[OutfitDict],
    ) -> list[str]:
        """Return one rationale string per outfit, same order as input.
        Each outfit dict is plain data (items' titles/colors/prices, score
        breakdown) — never a DB model, so this can't leak anything the
        engine didn't already decide to include."""
        ...
