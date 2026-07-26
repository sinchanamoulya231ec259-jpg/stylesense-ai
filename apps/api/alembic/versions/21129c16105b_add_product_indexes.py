"""add product indexes

Revision ID: 21129c16105b
Revises: da2dc82e1516
Create Date: 2026-07-24 13:21:28.023944

"""
from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '21129c16105b'
down_revision: str | Sequence[str] | None = 'da2dc82e1516'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "ix_products_category_gender_price",
        "products",
        ["category_id", "gender", "price_inr"],
    )
    op.create_index(
        "ix_products_occasion_tags",
        "products",
        ["occasion_tags"],
        postgresql_using="gin",
    )
    op.create_index(
        "ix_products_season_tags",
        "products",
        ["season_tags"],
        postgresql_using="gin",
    )


def downgrade() -> None:
    op.drop_index("ix_products_season_tags", table_name="products")
    op.drop_index("ix_products_occasion_tags", table_name="products")
    op.drop_index("ix_products_category_gender_price", table_name="products")
