from app.config.settings import settings
from app.geospatial.raster_service import RasterService
from app.modules.sst.schemas import SSTPointResponse, SSTBBoxResponse
import rasterio
from app.modules.sst.schemas import (
    SSTPointResponse,
    SSTBBoxResponse,
    SSTMetadataResponse,
)
class SSTService:
    RASTER_PATH = settings.SST_RASTER_PATH

    @classmethod
    def get_sst_at_point(
        cls,
        longitude: float,
        latitude: float,
    ) -> SSTPointResponse:
        result = RasterService.sample(
            raster_path=cls.RASTER_PATH,
            longitude=longitude,
            latitude=latitude,
        )

        return SSTPointResponse(
            status=result["status"],
            value=result["value"],
            longitude=longitude,
            latitude=latitude,
        )

    @classmethod
    def get_sst_bbox(
        cls,
        west: float,
        south: float,
        east: float,
        north: float,
        max_width: int = 512,
        max_height: int = 512,
    ) -> SSTBBoxResponse:
        result = RasterService.extract_bbox(
            raster_path=cls.RASTER_PATH,
            west=west,
            south=south,
            east=east,
            north=north,
            max_width=max_width,
            max_height=max_height,
        )

        valid_values = [
            value
            for row in result["data"]
            for value in row
            if value is not None
        ]

        result["min_value"] = min(valid_values) if valid_values else None
        result["max_value"] = max(valid_values) if valid_values else None

        return SSTBBoxResponse(**result)
    
    @classmethod
    def get_sst_metadata(cls) -> SSTMetadataResponse:
        try:
            with rasterio.open(cls.RASTER_PATH) as dataset:
                return SSTMetadataResponse(**dataset.meta)
        except (OSError, rasterio.errors.RasterioError):
            return SSTMetadataResponse(status="unavailable")
    @classmethod
    def get_metadata(cls) -> SSTMetadataResponse:
        try:
            with rasterio.open(cls.RASTER_PATH) as dataset:
                return SSTMetadataResponse(
                    status="available",
                    crs=str(dataset.crs) if dataset.crs else None,
                    bounds={
                        "west": dataset.bounds.left,
                        "south": dataset.bounds.bottom,
                        "east": dataset.bounds.right,
                        "north": dataset.bounds.top,
                    },
                    resolution=dataset.res,
                    width=dataset.width,
                    height=dataset.height,
                    nodata=dataset.nodata,
                    band_count=dataset.count,
                    observation_time=None,
                    timestamp_status="unknown",
                )

        except (OSError, rasterio.errors.RasterioError):
            return SSTMetadataResponse(
                status="unavailable",
                timestamp_status="unknown",
            )