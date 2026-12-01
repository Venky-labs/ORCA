from fastapi import APIRouter, HTTPException, Query

from app.modules.weather.schemas import WeatherResponse
from app.modules.weather.service import WeatherService


router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("/hourly", response_model=WeatherResponse)
def get_hourly_weather(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
    forecast_days: int = Query(7, ge=1, le=7),
):
    try:
        return WeatherService.get_hourly_forecast(
            longitude=longitude,
            latitude=latitude,
            forecast_days=forecast_days,
        )

    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Open-Meteo weather forecast is currently unavailable",
        ) from exc
