from typing import Literal

from pydantic import BaseModel


class CurrentVariableValue(BaseModel):
    name: str
    unit: str
    value: float | None


class CurrentPointResponse(BaseModel):
    status: Literal["available", "unavailable"]
    requested_coordinates: dict[str, float]
    grid_coordinates: dict[str, float]
    requested_depth_m: float
    grid_depth_m: float
    forecast_step: int
    forecast_time: str
    source: str | None = None
    data: dict[str, CurrentVariableValue]


class CurrentForecastRecord(BaseModel):
    forecast_step: int
    forecast_time: str
    data: dict[str, CurrentVariableValue]


class CurrentForecastResponse(BaseModel):
    requested_coordinates: dict[str, float]
    grid_coordinates: dict[str, float]
    requested_depth_m: float
    grid_depth_m: float
    total_steps: int
    source: str | None = None
    forecast_records: list[CurrentForecastRecord]
