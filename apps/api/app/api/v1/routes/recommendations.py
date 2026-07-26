from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.schemas.catalog import ProductRead
from app.schemas.recommendations import (
    OutfitResult,
    RecommendationRequest,
    RecommendationResponse,
)
from app.services.assembly.engine import build_recommendations

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.post("", response_model=RecommendationResponse)
async def post_recommendations(
    body: RecommendationRequest, db: AsyncSession = Depends(get_db)
) -> RecommendationResponse:
    outfits, message = await build_recommendations(
        db,
        occasion=body.occasion,
        budget_min=body.budget_min,
        budget_max=body.budget_max,
        gender=body.gender,
        preferred_colors=body.preferred_colors,
    )

    results = [
        OutfitResult(
            items=[ProductRead.model_validate(p) for p in outfit.items],
            total_price_inr=outfit.total_price_inr,
            compatibility_score=outfit.breakdown["overall"],
            score_breakdown={k: v for k, v in outfit.breakdown.items() if k != "overall"},
        )
        for outfit in outfits
    ]

    return RecommendationResponse(outfits=results, message=message)
