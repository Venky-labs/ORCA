from fastapi import APIRouter, Query

from app.modules.sst.schemas import SSTPointResponse, SSTBBoxResponse
from app.modules.sst.service import SSTService
from app.modules.sst.schemas import SSTMetadataResponse
router = APIRouter(prefix="/sst", tags=["SST"])


@router.get("/point", response_model=SSTPointResponse)
def get_sst_point(
    longitude: float = Query(..., ge=-180, le=180),
    latitude: float = Query(..., ge=-90, le=90),
):
    return SSTService.get_sst_at_point(
        longitude=longitude,
        latitude=latitude,
    )


@router.get("/bbox", response_model=SSTBBoxResponse)
def get_sst_bbox(
    west: float = Query(..., ge=-180, le=180),
    south: float = Query(..., ge=-90, le=90),
    east: float = Query(..., ge=-180, le=180),
    north: float = Query(..., ge=-90, le=90),
    max_width: int = Query(512, ge=1, le=1024),
    max_height: int = Query(512, ge=1, le=1024),
):
    return SSTService.get_sst_bbox(
        west=west,
        south=south,
        east=east,
        north=north,
        max_width=max_width,
        max_height=max_height,
    )
@router.get("/metadata", response_model=SSTMetadataResponse)
def get_sst_metadata():
    return SSTService.get_metadata()