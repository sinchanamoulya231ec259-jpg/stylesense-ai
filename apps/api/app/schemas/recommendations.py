from pydantic import BaseModel, Field

from app.schemas.catalog import ProductRead


class RecommendationRequest(BaseModel):
    occasion: str = Field(description="casual, weekend, office, festive, wedding, or formal")
    budget_min: int = Field(default=0, ge=0)
    budget_max: int = Field(ge=1)
    gender: str | None = Field(default=None, description="men, women, or unisex")
    preferred_colors: list[str] = Field(default_factory=list)
    style_keywords: list[str] = Field(
        default_factory=list,
        description="Captured for future use — not used in scoring yet (no semantic search).",
    )


class OutfitResult(BaseModel):
    items: list[ProductRead]
    total_price_inr: int
    compatibility_score: float
    score_breakdown: dict[str, float]


class RecommendationResponse(BaseModel):
    outfits: list[OutfitResult]
    message: str | None = None
