import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db
from app.repositories import catalog as repo
from app.schemas.catalog import (
    BrandRead,
    CategoryRead,
    ProductListResponse,
    ProductRead,
)

router = APIRouter(prefix="/products", tags=["catalog"])
categories_router = APIRouter(prefix="/categories", tags=["catalog"])
brands_router = APIRouter(prefix="/brands", tags=["catalog"])


@router.get("", response_model=ProductListResponse)
async def get_products(
    response: Response,
    page: int = Query(1, ge=1),
    page_size: int = Query(24, ge=1, le=100),
    slot: str | None = Query(None),
    gender: str | None = Query(None),
    min_price: int | None = Query(None, ge=0),
    max_price: int | None = Query(None, ge=0),
    db: AsyncSession = Depends(get_db),
) -> ProductListResponse:
    products, total = await repo.list_products(
        db,
        page=page,
        page_size=page_size,
        slot=slot,
        gender=gender,
        min_price=min_price,
        max_price=max_price,
    )
    # Seed catalog changes rarely; a short cache meaningfully cuts repeat
    # requests (e.g. paginating back and forth) without risking stale data
    # for long.
    response.headers["Cache-Control"] = "public, max-age=60"
    return ProductListResponse(
        items=[ProductRead.model_validate(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{product_id}", response_model=ProductRead)
async def get_product(
    product_id: uuid.UUID, response: Response, db: AsyncSession = Depends(get_db)
) -> ProductRead:
    product = await repo.get_product(db, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    response.headers["Cache-Control"] = "public, max-age=60"
    return ProductRead.model_validate(product)


@categories_router.get("", response_model=list[CategoryRead])
async def get_categories(
    response: Response, db: AsyncSession = Depends(get_db)
) -> list[CategoryRead]:
    categories = await repo.list_categories(db)
    # Taxonomy — effectively static between deploys.
    response.headers["Cache-Control"] = "public, max-age=300"
    return [CategoryRead.model_validate(c) for c in categories]


@brands_router.get("", response_model=list[BrandRead])
async def get_brands(
    response: Response, db: AsyncSession = Depends(get_db)
) -> list[BrandRead]:
    brands = await repo.list_brands(db)
    response.headers["Cache-Control"] = "public, max-age=300"
    return [BrandRead.model_validate(b) for b in brands]
