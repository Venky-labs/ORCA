import os
import tempfile
from pathlib import Path

import rasterio
import numpy as np

from app.config.settings import settings
from app.ingestion.sources.incois_chl import INCOISCHLClient


async def refresh_chl() -> dict:
    target = Path(settings.CHL_RASTER_PATH)
    target.parent.mkdir(parents=True, exist_ok=True)

    data = await INCOISCHLClient(timeout=120).fetch_raster()
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent,
            suffix=".tif",
            delete=False,
        ) as temp:
            temp.write(data)
            temp_path = Path(temp.name)

        # Validate the temporary raster before replacing the current one.
        with rasterio.open(temp_path) as dataset:
            if dataset.count < 1 or dataset.crs is None:
                raise ValueError("Downloaded CHL raster failed validation")

            width = dataset.width
            height = dataset.height
            crs = str(dataset.crs)

            if width <= 0 or height <= 0:
                raise ValueError("CHL raster has invalid dimensions")

            sample = dataset.read(
                1,
                out_shape=(min(128, height), min(128, width)),
                masked=True,
            )

            valid = sample.compressed()
            valid = valid[np.isfinite(valid)]

            if valid.size == 0:
                raise ValueError("CHL raster contains no usable data")

        # Atomic replacement on the same filesystem.
        os.replace(temp_path, target)
        temp_path = None

        return {
            "status": "success",
            "path": str(target),
            "width": width,
            "height": height,
            "crs": crs,
            "download_bytes": len(data),
        }

    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
