from app.ingestion.sources.incois_osf import INCOISOSFClient
from app.modules.osf.schemas import OSFPointResponse


class OSFService:

    @staticmethod
    def get_timeline() -> dict:
        client = INCOISOSFClient()
        return client.get_forecast_timeline()

    @staticmethod
    def get_point(
        longitude: float,
        latitude: float,
        forecast_step: int = 0,
        variables: list[str] | None = None,
    ) -> OSFPointResponse:

        client = INCOISOSFClient()

        result = client.get_point_forecast(
            longitude=longitude,
            latitude=latitude,
            forecast_step=forecast_step,
            variables=variables,
        )

        has_valid_data = any(
            item["value"] is not None
            for item in result["data"].values()
        )

        return OSFPointResponse(
            status="available" if has_valid_data else "unavailable",
            **result,
        )
