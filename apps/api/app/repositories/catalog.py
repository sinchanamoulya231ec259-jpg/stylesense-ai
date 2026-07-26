import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Brand, Category, Product


async def list_products(
    db: AsyncSession,
    *,
    page: int = 1,
    page_size: int = 24,
    slot: str | None = None,
    gender: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
) -> tuple[list[Product], int]:
    query = select(Product).where(Product.is_active.is_(True))
    count_query = (
        select(func.count()).select_from(Product).where(Product.is_active.is_(True))
    )

    if slot is not None:
        query = query.join(Category).where(Category.slot == slot)
        count_query = count_query.join(Category).where(Category.slot == slot)
    if gender is not None:
        query = query.where(Product.gender.in_([gender, "unisex"]))
        count_query = count_query.where(Product.gender.in_([gender, "unisex"]))
    if min_price is not None:
        query = query.where(Product.price_inr >= min_price)
        count_query = count_query.where(Product.price_inr >= min_price)
    if max_price is not None:
        query = query.where(Product.price_inr <= max_price)
        count_query = count_query.where(Product.price_inr <= max_price)

    total = (await db.execute(count_query)).scalar_one()

    query = (
        query.order_by(Product.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    products = (await db.execute(query)).scalars().all()

    return list(products), total


async def list_candidates_by_slot(
    db: AsyncSession, *, slot: str, gender: str | None
) -> list[Product]:
    query = (
        select(Product)
        .join(Category)
        .where(Product.is_active.is_(True), Category.slot == slot)
    )
    if gender is not None:
        query = query.where(Product.gender.in_([gender, "unisex"]))
    return list((await db.execute(query)).scalars().all())


async def get_product(db: AsyncSession, product_id: uuid.UUID) -> Product | None:
    query = select(Product).where(
        Product.id == product_id, Product.is_active.is_(True)
    )
    return (await db.execute(query)).scalar_one_or_none()


async def get_products_by_ids(
    db: AsyncSession, ids: list[uuid.UUID]
) -> dict[uuid.UUID, Product]:
    if not ids:
        return {}
    query = select(Product).where(Product.id.in_(ids))
    products = (await db.execute(query)).scalars().all()
    return {p.id: p for p in products}


async def list_categories(db: AsyncSession) -> list[Category]:
    return list((await db.execute(select(Category))).scalars().all())


async def list_brands(db: AsyncSession) -> list[Brand]:
    return list((await db.execute(select(Brand))).scalars().all())
