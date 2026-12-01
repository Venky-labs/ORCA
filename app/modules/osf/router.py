from fastapi import APIRouter, HTTPException, Query

from app.modules.osf.schemas import OSFPointResponse
from app.modules.osf.service import OSFService

router = APIRouter(prefix="/osf", tags=["OSF"])


@router.get("/timeline")
def get_osf_timeline():
    try:
        return OSFService.get_timeline()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="INCOIS OSF forecast timeline is currently unavailable",
        ) from exc


@router.get("/point", response_model=OSFPointResponse)
def get_osf_point(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
    forecast_step: int = Query(0, ge=0),
    variables: list[str] | None = Query(None),
):
    try:
        return OSFService.get_point(
            longitude=longitude,
            latitude=latitude,
            forecast_step=forecast_step,
            variables=variables,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="INCOIS OSF forecast data is currently unavailable",
        ) from exc
