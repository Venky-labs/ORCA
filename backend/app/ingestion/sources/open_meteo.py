from collections import OrderedDict
from copy import deepcopy
import math
import time

import httpx


API_URL = "https://api.open-meteo.com/v1/forecast"

HOURLY_VARIABLES = (
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "pressure_msl",
)

VARIABLE_METADATA = {
    "temperature_2m": {
        "name": "Air temperature",
        "unit": "°C",
    },
    "relative_humidity_2m": {
        "name": "Relative humidity",
        "unit": "%",
    },
    "precipitation": {
        "name": "Precipitation",
        "unit": "mm",
    },
    "pressure_msl": {
        "name": "Mean sea-level pressure",
        "unit": "hPa",
    },
}

CACHE_TTL = 300
CACHE_MAX_SIZE = 256

_forecast_cache = OrderedDict()


class OpenMeteoClient:

    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    def get_hourly_forecast(
        self,
        longitude: float,
        latitude: float,
        forecast_days: int = 7,
    ) -> dict:

        if not -180 <= longitude <= 180:
            raise ValueError("Longitude must be between -180 and 180")

        if not -90 <= latitude <= 90:
            raise ValueError("Latitude must be between -90 and 90")

        if not 1 <= forecast_days <= 7:
            raise ValueError("forecast_days must be between 1 and 7")

        cache_key = (
            longitude,
            latitude,
            forecast_days,
        )

        now = time.monotonic()
        cached = _forecast_cache.get(cache_key)

        if cached:
            cached_time, cached_result = cached

            if now - cached_time < CACHE_TTL:
                _forecast_cache.move_to_end(cache_key)
                return deepcopy(cached_result)

            del _forecast_cache[cache_key]

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": ",".join(HOURLY_VARIABLES),
            "forecast_days": forecast_days,
            "timezone": "UTC",
        }

        response = httpx.get(
            API_URL,
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()

        payload = response.json()

        if "error" in payload:
            raise RuntimeError(
                payload.get("reason", "Open-Meteo API returned an error")
            )

        hourly_data = payload.get("hourly")

        if not hourly_data or "time" not in hourly_data:
            raise RuntimeError(
                "Open-Meteo response does not contain hourly forecast data"
            )

        timestamps = hourly_data["time"]
        forecasts = []

        for variable in HOURLY_VARIABLES:
            if variable not in hourly_data:
                raise RuntimeError(
                    f"Missing variable in Open-Meteo response: {variable}"
                )

            if len(hourly_data[variable]) != len(timestamps):
                raise RuntimeError(
                    f"Inconsistent hourly data length for {variable}"
                )

        for index, timestamp in enumerate(timestamps):
            record = {"timestamp": timestamp}

            for variable in HOURLY_VARIABLES:
                raw_value = hourly_data[variable][index]

                if raw_value is None:
                    value = None
                else:
                    value = float(raw_value)

                    if not math.isfinite(value):
                        value = None

                record[variable] = value

            forecasts.append(record)

        result = {
            "requested_coordinates": {
                "longitude": longitude,
                "latitude": latitude,
            },
            "grid_coordinates": {
                "longitude": payload["longitude"],
                "latitude": payload["latitude"],
            },
            "elevation_m": payload.get("elevation"),
            "timezone": payload.get("timezone"),
            "utc_offset_seconds": payload.get("utc_offset_seconds"),
            "forecast_days": forecast_days,
            "source": API_URL,
            "hourly_units": payload.get("hourly_units", {}),
            "variables": VARIABLE_METADATA,
            "total_steps": len(forecasts),
            "hourly_forecasts": forecasts,
        }

        _forecast_cache[cache_key] = (
            time.monotonic(),
            result,
        )
        _forecast_cache.move_to_end(cache_key)

        while len(_forecast_cache) > CACHE_MAX_SIZE:
            _forecast_cache.popitem(last=False)

        return deepcopy(result)
