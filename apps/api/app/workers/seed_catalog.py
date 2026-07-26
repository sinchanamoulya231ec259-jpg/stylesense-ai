"""Seed the catalog with sample data.

Run with: ./.venv/bin/python -m app.workers.seed_catalog

`generate_seed_products()` is the swappable seam: it returns a flat list of
plain dicts. A real dataset importer or affiliate-feed adapter just needs to
return the same shape from a different source — the upsert logic below,
and everything downstream (routes, retrieval, assembly), stays unchanged.
"""

import asyncio
import itertools
import random
import uuid
from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import Base, async_session_factory, engine
from app.models import Brand, Category, Product


class SeedProduct(TypedDict):
    external_id: str
    source: str
    brand_name: str
    category_slug: str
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

BRANDS = [
    ("Aarna", "premium"),
    ("Northline", "mid"),
    ("Fieldstone", "mid"),
    ("Merit & Co", "premium"),
    ("Rowan Studio", "mid"),
    ("Basewear", "value"),
    ("Solstice", "mid"),
    ("Hartley", "premium"),
]

# (name, slug, slot)
CATEGORIES = [
    ("T-Shirts", "t-shirts", "top"),
    ("Shirts", "shirts", "top"),
    ("Kurtas", "kurtas", "top"),
    ("Trousers", "trousers", "bottom"),
    ("Jeans", "jeans", "bottom"),
    ("Skirts", "skirts", "bottom"),
    ("Sneakers", "sneakers", "footwear"),
    ("Formal Shoes", "formal-shoes", "footwear"),
    ("Sandals", "sandals", "footwear"),
    ("Belts", "belts", "accessory"),
    ("Watches", "watches", "accessory"),
    ("Bags", "bags", "accessory"),
]

COLORS = [
    ("Olive", "#5C6B47"),
    ("Slate Blue", "#3F5169"),
    ("Off-White", "#EDEAE2"),
    ("Charcoal", "#2B2D31"),
    ("Rust", "#A85C32"),
    ("Sage", "#8A9A7B"),
    ("Burgundy", "#6B2737"),
    ("Sand", "#C9B896"),
    ("Ink Navy", "#1B2A3D"),
    ("Camel", "#B08A5A"),
]

FABRICS = ["Cotton", "Linen", "Denim", "Wool blend", "Leather", "Suede", "Silk blend"]
PATTERNS = ["solid", "striped", "checked", "printed", "textured"]
GENDERS = ["men", "women", "unisex"]

OCCASIONS_BY_FORMALITY = {
    1: ["casual", "weekend"],
    2: ["casual", "office"],
    3: ["office", "festive"],
    4: ["festive", "wedding"],
    5: ["wedding", "formal"],
}
SEASONS = ["summer", "monsoon", "winter", "all"]


def generate_seed_products(count: int = 40) -> list[SeedProduct]:
    """Procedurally generate realistic-looking seed products.

    Not real inventory — see docs/00-spec.md §0.1 and ADR 0001. Combines
    real-world attribute pools so titles and attributes look plausible,
    without implying any actual product photography or licensing.
    """
    rng = random.Random(42)  # deterministic — reseeding gives the same catalog
    products: list[SeedProduct] = []

    category_cycle = itertools.cycle(CATEGORIES)
    for i in range(count):
        cat_name, cat_slug, slot = next(category_cycle)
        brand_name, _ = rng.choice(BRANDS)
        color_name, color_hex = rng.choice(COLORS)
        fabric = rng.choice(FABRICS)
        pattern = rng.choice(PATTERNS)
        gender = rng.choice(GENDERS)
        formality = rng.randint(1, 5)

        base_price = {
            "top": (699, 2999),
            "bottom": (999, 3999),
            "footwear": (1499, 5999),
            "accessory": (499, 4999),
        }[slot]
        price = rng.randint(*base_price)
        mrp = int(price * rng.uniform(1.1, 1.6))

        base_name = cat_name[:-1] if cat_name.endswith("s") else cat_name
        title = f"{brand_name} {fabric} {base_name} — {color_name}"

        products.append(
            {
                "external_id": f"seed-{i:04d}",
                "source": "seed",
                "brand_name": brand_name,
                "category_slug": cat_slug,
                "title": title,
                "description": (
                    f"{fabric} {pattern} {cat_name.lower()} in {color_name.lower()}, "
                    f"suited to {'/'.join(OCCASIONS_BY_FORMALITY[formality])} occasions."
                ),
                "gender": gender,
                "price_inr": price,
                "mrp_inr": mrp,
                "primary_color_name": color_name,
                "primary_color_hex": color_hex,
                "pattern": pattern,
                "formality_score": formality,
                "season_tags": rng.sample(SEASONS, k=rng.randint(1, 2)),
                "occasion_tags": OCCASIONS_BY_FORMALITY[formality],
                "fabric": fabric,
                "image_url": (
                    f"https://placehold.co/600x750/{color_hex.lstrip('#')}/"
                    f"{'ffffff' if _is_dark(color_hex) else '15171b'}"
                    f"?text={cat_name.replace(' ', '+')}"
                ),
            }
        )

    return products


def _is_dark(hex_color: str) -> bool:
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i : i + 2], 16) for i in (0, 2, 4))
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return luminance < 140


async def _get_or_create_brands(db: AsyncSession) -> dict[str, uuid.UUID]:
    existing = {b.name: b.id for b in (await db.execute(select(Brand))).scalars()}
    for name, tier in BRANDS:
        if name not in existing:
            slug = name.lower().replace(" & ", "-and-").replace(" ", "-")
            brand = Brand(name=name, slug=slug, tier=tier)
            db.add(brand)
            await db.flush()
            existing[name] = brand.id
    return existing


async def _get_or_create_categories(db: AsyncSession) -> dict[str, uuid.UUID]:
    existing = {c.slug: c.id for c in (await db.execute(select(Category))).scalars()}
    for name, slug, slot in CATEGORIES:
        if slug not in existing:
            category = Category(name=name, slug=slug, slot=slot)
            db.add(category)
            await db.flush()
            existing[slug] = category.id
    return existing


async def seed() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        brand_ids = await _get_or_create_brands(db)
        category_ids = await _get_or_create_categories(db)

        existing_external_ids = {
            p.external_id for p in (await db.execute(select(Product))).scalars()
        }

        created = 0
        for item in generate_seed_products():
            if item["external_id"] in existing_external_ids:
                continue
            db.add(
                Product(
                    external_id=item["external_id"],
                    source=item["source"],
                    brand_id=brand_ids[item["brand_name"]],
                    category_id=category_ids[item["category_slug"]],
                    title=item["title"],
                    description=item["description"],
                    gender=item["gender"],
                    price_inr=item["price_inr"],
                    mrp_inr=item["mrp_inr"],
                    primary_color_name=item["primary_color_name"],
                    primary_color_hex=item["primary_color_hex"],
                    pattern=item["pattern"],
                    formality_score=item["formality_score"],
                    season_tags=item["season_tags"],
                    occasion_tags=item["occasion_tags"],
                    fabric=item["fabric"],
                    image_url=item["image_url"],
                )
            )
            created += 1

        await db.commit()
        print(f"Seeded {created} new products ({len(existing_external_ids)} already present).")


if __name__ == "__main__":
    asyncio.run(seed())
