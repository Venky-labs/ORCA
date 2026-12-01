from fastapi import APIRouter, HTTPException, Query

from app.modules.currents.schemas import (
    CurrentPointResponse,
    CurrentForecastResponse,
)
from app.modules.currents.service import CurrentsService


router = APIRouter(prefix="/currents", tags=["Surface Currents"])


@router.get("/timeline")
def get_currents_timeline():
    try:
        return CurrentsService.get_timeline()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="INCOIS HYCOM currents timeline is currently unavailable",
        ) from exc


@router.get("/point", response_model=CurrentPointResponse)
def get_current_point(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
    forecast_step: int = Query(0, ge=0),
    depth: float = Query(0, ge=0, le=500),
):
    try:
        return CurrentsService.get_point(
            longitude=longitude,
            latitude=latitude,
            forecast_step=forecast_step,
            depth=depth,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="INCOIS HYCOM currents data is currently unavailable",
        ) from exc


@router.get("/forecast", response_model=CurrentForecastResponse)
def get_current_forecast(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
    depth: float = Query(0, ge=0, le=500),
):
    try:
        return CurrentsService.get_forecast(
            longitude=longitude,
            latitude=latitude,
            depth=depth,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="INCOIS HYCOM currents forecast is currently unavailable",
        ) from exc
