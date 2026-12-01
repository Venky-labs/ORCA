import httpx

from rasterio.io import MemoryFile


WCS_URL = "https://" + "incois.gov.in" + "/geoserver/PFZ-TUNA-SST-CHL/wcs"

COVERAGE_ID = "PFZ-TUNA-SST-CHL__chl"


class INCOISCHLClient:

    def __init__(self, timeout: float = 60.0):
        self.timeout = timeout

    async def fetch_raster(self) -> bytes:

        params = {
            "service": "WCS",
            "version": "2.0.1",
            "request": "GetCoverage",
            "coverageId": COVERAGE_ID,
            "format": "image/tiff",
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(WCS_URL, params=params)
            response.raise_for_status()

        data = response.content

        # Validate that the response is actually readable raster data.
        try:
            with MemoryFile(data) as memfile:
                with memfile.open() as dataset:
                    if dataset.count < 1:
                        raise ValueError("Raster contains no bands")
                    if dataset.crs is None:
                        raise ValueError("Raster CRS is missing")
        except Exception as exc:
            raise ValueError(
                "INCOIS returned data that could not be validated as a raster"
            ) from exc

        return data
