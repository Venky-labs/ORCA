from app.ingestion.sources.incois_currents import INCOISCurrentsClient
from app.modules.currents.schemas import (
    CurrentPointResponse,
    CurrentForecastResponse,
)


class CurrentsService:

    @staticmethod
    def get_timeline() -> dict:
        client = INCOISCurrentsClient()
        return client.get_forecast_timeline()

    @staticmethod
    def get_point(
        longitude: float,
        latitude: float,
        forecast_step: int = 0,
        depth: float = 0,
    ) -> CurrentPointResponse:
        client = INCOISCurrentsClient()

        result = client.get_point_forecast(
            longitude=longitude,
            latitude=latitude,
            forecast_step=forecast_step,
            depth=depth,
        )

        has_valid_data = any(
            item["value"] is not None
            for item in result["data"].values()
        )

        return CurrentPointResponse(
            status="available" if has_valid_data else "unavailable",
            **result,
        )

    @staticmethod
    def get_forecast(
        longitude: float,
        latitude: float,
        depth: float = 0,
    ) -> CurrentForecastResponse:
        client = INCOISCurrentsClient()

        result = client.get_point_time_series(
            longitude=longitude,
            latitude=latitude,
            depth=depth,
        )

        return CurrentForecastResponse(**result)
