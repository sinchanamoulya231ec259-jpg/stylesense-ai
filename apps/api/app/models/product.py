import uuid
from datetime import datetime

from sqlalchemy import ARRAY, Boolean, DateTime, ForeignKey, Integer, SmallInteger, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base
from app.models.brand import Brand
from app.models.category import Category


class Product(Base):
    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )

    # Provenance — kept from day one so the ingestion adapter can be swapped
    # for a real affiliate feed later without a schema change: a re-import
    # matches on (source, external_id), not on generated fields.
    external_id: Mapped[str] = mapped_column(String(255), nullable=False)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="seed")
    """e.g. "seed", "dataset:<name>", "affiliate:amazon"."""

    brand_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("brands.id"), nullable=False
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("categories.id"), nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    gender: Mapped[str] = mapped_column(String(20), nullable=False)
    """One of: men, women, unisex."""

    price_inr: Mapped[int] = mapped_column(Integer, nullable=False)
    mrp_inr: Mapped[int] = mapped_column(Integer, nullable=False)

    primary_color_name: Mapped[str] = mapped_column(String(60), nullable=False)
    primary_color_hex: Mapped[str] = mapped_column(String(7), nullable=False)
    pattern: Mapped[str] = mapped_column(String(30), nullable=False)
    """solid, striped, checked, printed, textured."""

    formality_score: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    """1 (very casual) to 5 (formal). See docs/00-spec.md §9.6."""

    season_tags: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)
    occasion_tags: Mapped[list[str]] = mapped_column(ARRAY(String), nullable=False)

    fabric: Mapped[str] = mapped_column(String(60), nullable=False)
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    brand: Mapped[Brand] = relationship(lazy="joined")
    category: Mapped[Category] = relationship(lazy="joined")
