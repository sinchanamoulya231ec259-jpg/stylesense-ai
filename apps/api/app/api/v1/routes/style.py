from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.integrations.llm.factory import get_llm_provider
from app.schemas.catalog import ProductRead
from app.schemas.style import (
    OutfitWithRationale,
    RefineRequest,
    RefineResponse,
    StylePromptRequest,
    StylePromptResponse,
)
from app.services.assembly.engine import build_recommendations, refine_outfit
from app.services.intent.parser import parse_style_brief
from app.services.stylist.rationale import generate_rationales

router = APIRouter(prefix="/style", tags=["style"])


@router.post("/prompt", response_model=StylePromptResponse)
async def post_style_prompt(
    body: StylePromptRequest, db: AsyncSession = Depends(get_db)
) -> StylePromptResponse:
    provider = get_llm_provider()

    brief, parse_used_llm = await parse_style_brief(body.prompt, provider)

    outfits, engine_message = await build_recommendations(
        db,
        occasion=brief.occasion,
        budget_min=brief.budget_min,
        budget_max=brief.budget_max,
        gender=brief.gender,
        preferred_colors=brief.preferred_colors,
    )

    rationales: list[str] = []
    rationale_used_llm = False
    if outfits:
        rationales, rationale_used_llm = await generate_rationales(
            outfits, occasion=brief.occasion, provider=provider
        )

    results = [
        OutfitWithRationale(
            items=[ProductRead.model_validate(p) for p in outfit.items],
            total_price_inr=outfit.total_price_inr,
            compatibility_score=outfit.breakdown["overall"],
            score_breakdown={
                k: v for k, v in outfit.breakdown.items() if k != "overall"
            },
            rationale=rationales[i] if i < len(rationales) else None,
        )
        for i, outfit in enumerate(outfits)
    ]

    message = engine_message
    if brief.missing_fields:
        assumed = ", ".join(brief.missing_fields)
        note = f"Assumed defaults for: {assumed}."
        message = f"{message} {note}" if message else note

    return StylePromptResponse(
        parsed_brief=brief,
        outfits=results,
        message=message,
        llm_used=parse_used_llm or rationale_used_llm,
    )


@router.post("/refine", response_model=RefineResponse)
async def post_style_refine(
    body: RefineRequest, db: AsyncSession = Depends(get_db)
) -> RefineResponse:
    provider = get_llm_provider()

    outfit, engine_message = await refine_outfit(
        db,
        occasion=body.occasion,
        budget_min=body.budget_min,
        budget_max=body.budget_max,
        gender=body.gender,
        preferred_colors=body.preferred_colors,
        current_item_ids=body.current_item_ids,
        locked_slots=set(body.locked_slots),
        action=body.action,
        swap_slot=body.swap_slot,
    )

    if outfit is None:
        return RefineResponse(outfit=None, message=engine_message, llm_used=False)

    rationales, llm_used = await generate_rationales(
        [outfit], occasion=body.occasion, provider=provider
    )

    result = OutfitWithRationale(
        items=[ProductRead.model_validate(p) for p in outfit.items],
        total_price_inr=outfit.total_price_inr,
        compatibility_score=outfit.breakdown["overall"],
        score_breakdown={k: v for k, v in outfit.breakdown.items() if k != "overall"},
        rationale=rationales[0] if rationales else None,
    )

    return RefineResponse(outfit=result, message=engine_message, llm_used=llm_used)
