from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.catalog import ProductRead
from app.services.scoring.heuristics import OCCASION_FORMALITY

ALLOWED_OCCASIONS = list(OCCASION_FORMALITY.keys())

RefinementAction = Literal[
    "swap", "regenerate", "cheaper", "dressier", "more_casual", "more_colorful"
]


class LLMParsedBrief(BaseModel):
    """What either the LLM or the fallback parser produces from free text."""

    occasion: str
    budget_min: int = 0
    budget_max: int
    gender: str | None = None
    preferred_colors: list[str] = Field(default_factory=list)
    style_keywords: list[str] = Field(default_factory=list)
    missing_fields: list[str] = Field(default_factory=list)
    """Fields the parser couldn't find and had to default — drives the
    "here's what we assumed" message shown in the UI."""


class StylePromptRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=500)


class OutfitWithRationale(BaseModel):
    items: list[ProductRead]
    total_price_inr: int
    compatibility_score: float
    score_breakdown: dict[str, float]
    rationale: str | None = None


class StylePromptResponse(BaseModel):
    parsed_brief: LLMParsedBrief
    outfits: list[OutfitWithRationale]
    message: str | None = None
    llm_used: bool
    """False whenever the deterministic fallback handled parsing or
    rationale (no API key configured, or the LLM call failed) — surfaced
    so the UI and this response are never lying about how the result was
    produced."""


class RefineRequest(BaseModel):
    occasion: str
    budget_min: int = 0
    budget_max: int
    gender: str | None = None
    preferred_colors: list[str] = Field(default_factory=list)

    current_item_ids: dict[str, UUID | None]
    """Keys: top, bottom, footwear, accessory (accessory may be null)."""
    locked_slots: list[str] = Field(default_factory=list)
    action: RefinementAction
    swap_slot: str | None = None
    """Required when action == "swap" — the one slot to replace."""


class RefineResponse(BaseModel):
    outfit: OutfitWithRationale | None
    message: str | None = None
    llm_used: bool
