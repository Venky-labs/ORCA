import re
import time
from collections import OrderedDict
from datetime import datetime
from urllib.parse import urljoin
from xml.etree import ElementTree

import numpy as np
import requests
import xarray as xr


CATALOG_URL = "https://incois.gov.in/thredds/catalog/osf/ww3/catalog.xml"
OPENDAP_BASE = "https://incois.gov.in/thredds/dodsC/"
DATASET_PATTERN = re.compile(r"rsmc_combined_ww3_(\d{8})\.nc$")

CATALOG_CACHE_TTL = 900
POINT_CACHE_TTL = 300
POINT_CACHE_MAX_SIZE = 256

_cached_dataset_url = None
_catalog_cache_time = 0.0
_point_cache = OrderedDict()

SUPPORTED_VARIABLES = {
    "HS": {"name": "Wave height", "unit": "m"},
    "T02": {"name": "Mean wave period", "unit": "s"},
    "MWD": {"name": "Mean wave direction", "unit": "degrees"},
    "PWD": {"name": "Principal wave direction", "unit": "degrees"},
    "UWND": {"name": "Eastward wind component", "unit": "m/s"},
    "VWND": {"name": "Northward wind component", "unit": "m/s"},
}


class INCOISOSFClient:
    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout

    def discover_latest_dataset(self) -> str:
        global _cached_dataset_url, _catalog_cache_time

        now = time.monotonic()

        if (
            _cached_dataset_url
            and now - _catalog_cache_time < CATALOG_CACHE_TTL
        ):
            return _cached_dataset_url

        response = requests.get(CATALOG_URL, timeout=self.timeout)
        response.raise_for_status()

        root = ElementTree.fromstring(response.content)
        datasets = []

        for element in root.iter():
            if element.tag.endswith("dataset"):
                path = element.attrib.get("urlPath", "")
                match = DATASET_PATTERN.search(path)

                if match:
                    date = datetime.strptime(match.group(1), "%Y%m%d")
                    datasets.append((date, path))

        if not datasets:
            raise RuntimeError("No suitable OSF forecast dataset found")

        _, latest_path = max(datasets, key=lambda item: item[0])
        dataset_url = urljoin(OPENDAP_BASE, latest_path)

        _cached_dataset_url = dataset_url
        _catalog_cache_time = time.monotonic()

        return dataset_url

    def open_latest_dataset(self):
        return xr.open_dataset(
            self.discover_latest_dataset(),
            engine="netcdf4",
        )

    def get_forecast_timeline(self) -> dict:
        dataset_url = self.discover_latest_dataset()
        ds = xr.open_dataset(dataset_url, engine="netcdf4")

        try:
            timestamps = [
                np.datetime_as_string(np.datetime64(value), unit="s")
                for value in ds.TIME.values
            ]

            return {
                "source": dataset_url,
                "total_steps": len(timestamps),
                "forecast_steps": [
                    {"step": index, "timestamp": timestamp}
                    for index, timestamp in enumerate(timestamps)
                ],
            }
        finally:
            ds.close()

    def get_point_forecast(
        self,
        longitude: float,
        latitude: float,
        forecast_step: int = 0,
        variables: list[str] | None = None,
    ) -> dict:
        variables = variables or list(SUPPORTED_VARIABLES)

        invalid_variables = set(variables) - set(SUPPORTED_VARIABLES)
        if invalid_variables:
            raise ValueError(
                f"Unsupported variables: {sorted(invalid_variables)}"
            )

        dataset_url = self.discover_latest_dataset()
        normalized_variables = tuple(sorted(set(variables)))

        cache_key = (
            dataset_url,
            longitude,
            latitude,
            forecast_step,
            normalized_variables,
        )

        now = time.monotonic()
        cached = _point_cache.get(cache_key)

        if cached:
            cached_time, cached_result = cached

            if now - cached_time < POINT_CACHE_TTL:
                _point_cache.move_to_end(cache_key)
                return cached_result.copy()

            del _point_cache[cache_key]

        ds = xr.open_dataset(dataset_url, engine="netcdf4")

        try:
            if forecast_step < 0 or forecast_step >= len(ds.TIME):
                raise ValueError(
                    f"forecast_step must be between 0 and {len(ds.TIME) - 1}"
                )

            lon_min = float(ds.IOXAXIS.min())
            lon_max = float(ds.IOXAXIS.max())
            lat_min = float(ds.IOYAXIS.min())
            lat_max = float(ds.IOYAXIS.max())

            if not (lon_min <= longitude <= lon_max and lat_min <= latitude <= lat_max):
                raise ValueError(
                    f"Coordinates outside OSF dataset bounds. "
                    f"Longitude: {lon_min} to {lon_max}, "
                    f"Latitude: {lat_min} to {lat_max}"
                )

            point = ds.sel(
                IOXAXIS=longitude,
                IOYAXIS=latitude,
                method="nearest",
            )

            timestamp = np.datetime_as_string(np.datetime64(point.TIME.isel(TIME=forecast_step).values), unit="s")

            result = {
                "requested_coordinates": {
                    "longitude": longitude,
                    "latitude": latitude,
                },
                "grid_coordinates": {
                    "longitude": float(point.IOXAXIS.values),
                    "latitude": float(point.IOYAXIS.values),
                },
                "forecast_step": forecast_step,
                "forecast_time": timestamp,
                "source": dataset_url,
                "data": {},
            }

            for variable in variables:
                raw_value = point[variable].isel(TIME=forecast_step).values
                value = float(raw_value)

                if not np.isfinite(value) or value <= -1e30:
                    value = None

                result["data"][variable] = {
                    "name": SUPPORTED_VARIABLES[variable]["name"],
                    "unit": SUPPORTED_VARIABLES[variable]["unit"],
                    "value": value,
                }

            if "UWND" in result["data"] and "VWND" in result["data"]:
                u = result["data"]["UWND"]["value"]
                v = result["data"]["VWND"]["value"]

                if u is not None and v is not None:
                    wind_speed = float(np.sqrt(u**2 + v**2))
                    wind_direction = float(
                        (np.degrees(np.arctan2(-u, -v)) + 360) % 360
                    )
                else:
                    wind_speed = None
                    wind_direction = None

                result["data"]["WIND_SPEED"] = {
                    "name": "Wind speed",
                    "unit": "m/s",
                    "value": wind_speed,
                }
                result["data"]["WIND_DIRECTION"] = {
                    "name": "Wind direction (from)",
                    "unit": "degrees",
                    "value": wind_direction,
                }

        finally:
            ds.close()

        _point_cache[cache_key] = (time.monotonic(), result)
        _point_cache.move_to_end(cache_key)

        while len(_point_cache) > POINT_CACHE_MAX_SIZE:
            _point_cache.popitem(last=False)

        return result.copy()
