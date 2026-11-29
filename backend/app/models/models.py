import uuid

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry

from app.db.database import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(100), unique=True)
    dataset_type: Mapped[str] = mapped_column(String(50))
    endpoint_url: Mapped[str] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ingestion_runs: Mapped[list["IngestionRun"]] = relationship(
        back_populates="source"
    )


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_sources.id")
    )
    started_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    finished_at: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="running")
    records_received: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text)
    source_timestamp: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    checksum: Mapped[str | None] = mapped_column(String(64))

    source: Mapped["DataSource"] = relationship(back_populates="ingestion_runs")
    pfz_features: Mapped[list["PFZFeature"]] = relationship(
        back_populates="ingestion_run"
    )
    raster_products: Mapped[list["RasterProduct"]] = relationship(
        back_populates="ingestion_run"
    )


class PFZFeature(Base):
    __tablename__ = "pfz_features"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source_feature_id: Mapped[str | None] = mapped_column(String(100))
    source_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ingestion_runs.id")
    )
    state_name: Mapped[str | None] = mapped_column(String(100))
    sector_boundary: Mapped[str | None] = mapped_column(String(255))
    sector_boundary_1: Mapped[str | None] = mapped_column(String(255))
    julian_day: Mapped[str | None] = mapped_column(String(10))
    year: Mapped[int | None] = mapped_column(Integer)
    uid: Mapped[str | None] = mapped_column(String(100))
    length: Mapped[float | None] = mapped_column(Float)

    geometry: Mapped[object] = mapped_column(
        Geometry("MULTILINESTRING", srid=4326), nullable=False
    )
    properties_raw: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    ingestion_run: Mapped["IngestionRun"] = relationship(
        back_populates="pfz_features"
    )


class RasterProduct(Base):
    __tablename__ = "raster_products"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    source_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ingestion_runs.id")
    )
    dataset_type: Mapped[str] = mapped_column(String(10))
    storage_path: Mapped[str] = mapped_column(Text)
    file_format: Mapped[str | None] = mapped_column(String(20))
    crs: Mapped[str | None] = mapped_column(String(50))
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
    pixel_type: Mapped[str | None] = mapped_column(String(50))
    nodata_value: Mapped[float | None] = mapped_column(Float)
    min_value: Mapped[float | None] = mapped_column(Float)
    max_value: Mapped[float | None] = mapped_column(Float)
    source_timestamp: Mapped[DateTime | None] = mapped_column(DateTime(timezone=True))
    fetched_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    footprint: Mapped[object | None] = mapped_column(
        Geometry("POLYGON", srid=4326)
    )

    ingestion_run: Mapped["IngestionRun"] = relationship(
        back_populates="raster_products"
    )

    __table_args__ = (
        CheckConstraint("dataset_type IN ('sst', 'chl')", name="ck_raster_dataset_type"),
    )
