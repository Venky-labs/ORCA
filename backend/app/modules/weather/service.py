from app.ingestion.sources.open_meteo import OpenMeteoClient
from app.modules.weather.schemas import WeatherResponse


class WeatherService:

    @staticmethod
    def get_hourly_forecast(
        longitude: float,
        latitude: float,
        forecast_days: int = 7,
    ) -> WeatherResponse:

        client = OpenMeteoClient()

        result = client.get_hourly_forecast(
            longitude=longitude,
            latitude=latitude,
            forecast_days=forecast_days,
        )

        return WeatherResponse(**result)
