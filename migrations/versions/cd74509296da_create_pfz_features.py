"""create pfz features

Revision ID: cd74509296da
Revises:
Create Date: 2026-11-29
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from geoalchemy2 import Geometry

revision = "cd74509296da"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "pfz_features",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("uid", sa.String(length=50), nullable=False),
        sa.Column("source_feature_id", sa.String(length=100), nullable=True),
        sa.Column("state_name", sa.String(length=100), nullable=True),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("julian_day", sa.Integer(), nullable=True),
        sa.Column("serial_number", sa.String(length=50), nullable=True),
        sa.Column("sector_boundary", sa.String(length=50), nullable=True),
        sa.Column("length", sa.Float(), nullable=True),
        sa.Column(
            "geometry",
            Geometry(geometry_type="MULTILINESTRING", srid=4326, spatial_index=False),
            nullable=False,
        ),
        sa.Column("raw_properties", postgresql.JSONB(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "idx_pfz_features_geometry",
        "pfz_features",
        ["geometry"],
        unique=False,
        postgresql_using="gist",
    )

    op.create_index(
        "ix_pfz_features_uid",
        "pfz_features",
        ["uid"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_pfz_features_uid", table_name="pfz_features")
    op.drop_index(
        "idx_pfz_features_geometry",
        table_name="pfz_features",
        postgresql_using="gist",
    )
    op.drop_table("pfz_features")
