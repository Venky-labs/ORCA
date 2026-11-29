from typing import Literal

from pydantic import BaseModel


class SSTPointResponse(BaseModel):
    status: Literal["valid", "nodata", "out_of_bounds"]
    value: float | None = None
    longitude: float
    latitude: float
    unit: str = "°C"
    source: str = "INCOIS"


class SSTBBoxResponse(BaseModel):
    status: Literal["valid", "out_of_bounds"]
    data: list[list[float | None]]
    width: int
    height: int
    bounds: dict[str, float]
    raster_bounds: dict[str, float] | None = None
    crs: str | None = None
    nodata: float | None = None
    unit: str = "°C"
    source: str = "INCOIS"
    min_value: float | None = None
    max_value: float | None = None
class SSTMetadataResponse(BaseModel):
    status: Literal["available", "unavailable"]
    source: str = "INCOIS"
    product: str = "Sea Surface Temperature"
    unit: str = "°C"
    crs: str | None = None
    bounds: dict[str, float] | None = None
    resolution: tuple[float, float] | None = None
    width: int | None = None
    height: int | None = None
    nodata: float | None = None
    band_count: int | None = None
    observation_time: str | None = None
    timestamp_status: str = "unknown"
    