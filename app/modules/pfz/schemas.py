from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PFZFeatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uid: str
    source_feature_id: str | None = None
    state_name: str | None = None
    year: int | None = None
    julian_day: int | None = None
    serial_number: str | None = None
    sector_boundary: str | None = None
    length: float | None = None
    geometry: dict
    raw_properties: dict
    fetched_at: datetime


class PFZListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    features: list[PFZFeatureResponse]


class PFZIngestionResponse(BaseModel):
    source: str
    fetched_count: int
    processed_count: int
    stored_count: int
    status: str
