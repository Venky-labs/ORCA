from datetime import datetime, timezone

from geoalchemy2 import Geometry
from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class PFZFeature(Base):
    __tablename__ = "pfz_features"

    id: Mapped[int] = mapped_column(primary_key=True)

    uid: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    source_feature_id: Mapped[str | None] = mapped_column(String(100))

    state_name: Mapped[str | None] = mapped_column(String(100))
    year: Mapped[int | None] = mapped_column(Integer)
    julian_day: Mapped[int | None] = mapped_column(Integer)
    serial_number: Mapped[str | None] = mapped_column(String(50))

    sector_boundary: Mapped[str | None] = mapped_column(String(50))
    length: Mapped[float | None] = mapped_column(Float)

    geometry = mapped_column(
        Geometry(
            geometry_type="MULTILINESTRING",
            srid=4326,
        ),
        nullable=False,
    )

    raw_properties: Mapped[dict] = mapped_column(JSONB, nullable=False)

    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
