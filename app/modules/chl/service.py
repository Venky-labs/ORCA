import math
from pathlib import Path

import rasterio

from app.config.settings import settings
from app.geospatial.raster_service import RasterService


class CHLService:
    def __init__(self):
        self.raster_path = settings.CHL_RASTER_PATH
        self.raster_service = RasterService()

    def get_point(self, longitude: float, latitude: float):
        result = self.raster_service.sample(
            self.raster_path, longitude, latitude
        )

        value = result.get("value")

        if result.get("status") == "out_of_bounds":
            return {
                "status": "out_of_bounds",
                "value": None,
                "longitude": longitude,
                "latitude": latitude,
            }

        if value is None or not math.isfinite(value):
            return {
                "status": "nodata",
                "value": None,
                "longitude": longitude,
                "latitude": latitude,
            }

        return {
            "status": "valid",
            "value": value,
            "longitude": longitude,
            "latitude": latitude,
        }

    def get_bbox(self, west, south, east, north, width, height):
        result = self.raster_service.extract_bbox(
            self.raster_path,
            west,
            south,
            east,
            north,
            width,
            height,
        )

        if result.get("status") == "out_of_bounds":
            return result

        values = [
            value
            for row in result["data"]
            for value in row
            if value is not None and math.isfinite(value)
        ]

        result["min_value"] = min(values) if values else None
        result["max_value"] = max(values) if values else None

        return result

    def get_metadata(self):
        if not Path(self.raster_path).exists():
            return {"status": "unavailable"}

        try:
            with rasterio.open(self.raster_path) as dataset:
                bounds = dataset.bounds

                return {
                    "status": "available",
                    "crs": str(dataset.crs) if dataset.crs else None,
                    "bounds": {
                        "west": bounds.left,
                        "south": bounds.bottom,
                        "east": bounds.right,
                        "north": bounds.top,
                    },
                    "resolution": dataset.res,
                    "width": dataset.width,
                    "height": dataset.height,
                    "nodata": dataset.nodata,
                    "band_count": dataset.count,
                    "observation_time": None,
                    "timestamp_status": "unknown",
                }

        except Exception:
            return {"status": "unavailable"}
