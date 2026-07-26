import uuid

from pydantic import BaseModel, ConfigDict


class BrandRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    slug: str
    tier: str


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    parent_id: uuid.UUID | None
    slot: str
    name: str
    slug: str


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: str
    gender: str
    price_inr: int
    mrp_inr: int
    primary_color_name: str
    primary_color_hex: str
    pattern: str
    formality_score: int
    season_tags: list[str]
    occasion_tags: list[str]
    fabric: str
    image_url: str
    brand: BrandRead
    category: CategoryRead


class ProductListResponse(BaseModel):
    items: list[ProductRead]
    total: int
    page: int
    page_size: int
