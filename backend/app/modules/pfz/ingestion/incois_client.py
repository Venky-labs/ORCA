
import httpx


INCOIS_PFZ_URL = (
    "https://incois.gov.in/geoserver/PFZ_Automation/ows"
    "?service=WFS"
    "&version=1.1.0"
    "&request=GetFeature"
    "&typeName=PFZ_Automation:pfzlines"
    "&outputFormat=application/json"
)


async def fetch_pfz_geojson() -> dict:
    timeout = httpx.Timeout(30.0)

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(INCOIS_PFZ_URL)
        response.raise_for_status()
        data = response.json()

    if data.get("type") != "FeatureCollection":
        raise ValueError("INCOIS returned an invalid GeoJSON FeatureCollection")

    features = data.get("features")

    if not isinstance(features, list):
        raise ValueError("GeoJSON features must be a list")

    return data
