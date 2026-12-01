import math

import rasterio
from rasterio.enums import Resampling
from rasterio.windows import Window, from_bounds


class RasterService:
    @staticmethod
    def sample(
        raster_path: str,
        longitude: float,
        latitude: float,
        band: int = 1,
    ) -> dict:
        with rasterio.open(raster_path) as dataset:
            if dataset.crs is None:
                raise ValueError("Raster CRS is missing")

            if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
                raise ValueError("Invalid geographic coordinates")

            if band < 1 or band > dataset.count:
                raise ValueError("Invalid raster band")

            if not (
                dataset.bounds.left <= longitude <= dataset.bounds.right
                and dataset.bounds.bottom <= latitude <= dataset.bounds.top
            ):
                return {"status": "out_of_bounds", "value": None}

            row, col = dataset.index(longitude, latitude)
            window = Window(col, row, 1, 1)
            value = dataset.read(band, window=window)[0, 0].item()

            if not math.isfinite(value) or value == dataset.nodata:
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
                "row": row,
                "column": col,
                "crs": dataset.crs.to_string(),
            }

    @staticmethod
    def extract_bbox(
        raster_path: str,
        west: float,
        south: float,
        east: float,
        north: float,
        max_width: int = 512,
        max_height: int = 512,
        band: int = 1,
    ) -> dict:
        if not (-180 <= west < east <= 180):
            raise ValueError("Invalid longitude bounds")

        if not (-90 <= south < north <= 90):
            raise ValueError("Invalid latitude bounds")

        if max_width < 1 or max_height < 1:
            raise ValueError("Output dimensions must be positive")

        with rasterio.open(raster_path) as dataset:
            if dataset.crs is None:
                raise ValueError("Raster CRS is missing")

            if band < 1 or band > dataset.count:
                raise ValueError("Invalid raster band")

            requested_window = from_bounds(
                west, south, east, north, dataset.transform
            )

            raster_window = Window(
                0, 0, dataset.width, dataset.height
            )

            window = requested_window.intersection(raster_window)

            if window.width <= 0 or window.height <= 0:
                return {
                    "status": "out_of_bounds",
                    "data": [],
                    "width": 0,
                    "height": 0,
                }

            output_width = min(max_width, math.ceil(window.width))
            output_height = min(max_height, math.ceil(window.height))

            data = dataset.read(
                band,
                window=window,
                out_shape=(output_height, output_width),
                resampling=Resampling.average,
                masked=True,
            )

            grid = data.filled(float("nan")).tolist()

            # Convert NoData and non-finite values to JSON-safe nulls.
            grid = [
                [
                    None if not math.isfinite(value) else value
                    for value in row
                ]
                for row in grid
            ]

            transform = dataset.window_transform(window)
            output_pixel_width = transform.a * window.width / output_width
            output_pixel_height = transform.e * window.height / output_height

            return {
                "status": "valid",
                "data": grid,
                "width": output_width,
                "height": output_height,
                "bounds": {
                    "west": west,
                    "south": south,
                    "east": east,
                    "north": north,
                },
                "raster_bounds": {
                    "west": transform.c,
                    "north": transform.f,
                    "east": transform.c + output_pixel_width * output_width,
                    "south": transform.f + output_pixel_height * output_height,
                },
                "crs": dataset.crs.to_string(),
                "nodata": dataset.nodata,
            }
