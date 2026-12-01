from typing import Literal

from pydantic import BaseModel


class OSFVariableValue(BaseModel):
    name: str
    unit: str
    value: float | None


class OSFPointResponse(BaseModel):
    status: Literal["available", "unavailable"]
    requested_coordinates: dict[str, float]
    grid_coordinates: dict[str, float]
    forecast_step: int
    forecast_time: str
    source: str | None = None
    data: dict[str, OSFVariableValue]
