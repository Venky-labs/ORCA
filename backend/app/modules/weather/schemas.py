from pydantic import BaseModel


class WeatherVariableMetadata(BaseModel):
    name: str
    unit: str


class HourlyWeatherForecast(BaseModel):
    timestamp: str
    temperature_2m: float | None
    relative_humidity_2m: float | None
    precipitation: float | None
    pressure_msl: float | None


class WeatherResponse(BaseModel):
    requested_coordinates: dict[str, float]
    grid_coordinates: dict[str, float]
    elevation_m: float | None = None
    timezone: str | None = None
    utc_offset_seconds: int | None = None
    forecast_days: int
    source: str
    hourly_units: dict[str, str]
    variables: dict[str, WeatherVariableMetadata]
    total_steps: int
    hourly_forecasts: list[HourlyWeatherForecast]
