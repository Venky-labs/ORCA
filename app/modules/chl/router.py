from fastapi import APIRouter, Query

from app.modules.chl.service import CHLService
from app.modules.chl.schemas import (
    CHLPointResponse,
    CHLBBoxResponse,
    CHLMetadataResponse,
)

router = APIRouter(prefix="/chl", tags=["CHL"])
service = CHLService()


@router.get("/point", response_model=CHLPointResponse)
def get_chl_point(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
):
    return service.get_point(longitude, latitude)


@router.get("/bbox", response_model=CHLBBoxResponse)
def get_chl_bbox(
    west: float = Query(..., ge=-180, le=180),
    south: float = Query(..., ge=-90, le=90),
    east: float = Query(..., ge=-180, le=180),
    north: float = Query(..., ge=-90, le=90),
    width: int = Query(100, ge=1, le=500),
    height: int = Query(100, ge=1, le=500),
):
    if west >= east or south >= north:
        return {
            "status": "out_of_bounds",
            "data": [],
            "width": 0,
            "height": 0,
            "bounds": {
                "west": west,
                "south": south,
                "east": east,
                "north": north,
            },
        }

    return service.get_bbox(west, south, east, north, width, height)


@router.get("/metadata", response_model=CHLMetadataResponse)
def get_chl_metadata():
    return service.get_metadata()


@router.get("/refresh-status")
def get_chl_refresh_status():
    from app.ingestion.scheduler import chl_refresh_status

    return chl_refresh_status.copy()
