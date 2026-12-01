import re
import time
from collections import OrderedDict
from copy import deepcopy
from datetime import datetime
from urllib.parse import urljoin
from xml.etree import ElementTree

import numpy as np
import requests
import xarray as xr


CATALOG_URL = (
    "https://incois.gov.in/thredds/catalog/osf/currents2/catalog.xml"
)
OPENDAP_BASE = "https://incois.gov.in/thredds/dodsC/"
DATASET_PATTERN = re.compile(r"RSMC_hycom_(\d{8})\.nc$")

CATALOG_CACHE_TTL = 900
POINT_CACHE_TTL = 300
POINT_CACHE_MAX_SIZE = 256

_cached_dataset_url = None
_catalog_cache_time = 0.0
_point_cache = OrderedDict()

SUPPORTED_VARIABLES = {
    "UVEL": {
        "name": "Eastward current component",
        "unit": "m/s",
    },
    "VVEL": {
        "name": "Northward current component",
        "unit": "m/s",
    },
}

SUPPORTED_DEPTHS = (0, 10, 50, 100, 250, 500)


class INCOISCurrentsClient:

    def __init__(self, timeout: float = 60.0):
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
            raise RuntimeError(
                "No suitable INCOIS HYCOM currents dataset found"
            )

        _, latest_path = max(datasets, key=lambda item: item[0])

        dataset_url = urljoin(OPENDAP_BASE, latest_path)

        _cached_dataset_url = dataset_url
        _catalog_cache_time = time.monotonic()

        return dataset_url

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
        depth: float = 0,
    ) -> dict:

        dataset_url = self.discover_latest_dataset()

        cache_key = (
            dataset_url,
            round(longitude, 5),
            round(latitude, 5),
            forecast_step,
            depth,
        )

        now = time.monotonic()
        cached = _point_cache.get(cache_key)

        if cached:
            cached_time, cached_result = cached

            if now - cached_time < POINT_CACHE_TTL:
                _point_cache.move_to_end(cache_key)
                return deepcopy(cached_result)

            del _point_cache[cache_key]

        ds = xr.open_dataset(dataset_url, engine="netcdf4")

        try:
            if forecast_step < 0 or forecast_step >= len(ds.TIME):
                raise ValueError(
                    f"forecast_step must be between 0 and "
                    f"{len(ds.TIME) - 1}"
                )

            lon_min = float(ds.LON.min().values)
            lon_max = float(ds.LON.max().values)
            lat_min = float(ds.LAT.min().values)
            lat_max = float(ds.LAT.max().values)

            if not (
                lon_min <= longitude <= lon_max
                and lat_min <= latitude <= lat_max
            ):
                raise ValueError(
                    "Coordinates outside HYCOM dataset bounds. "
                    f"Longitude: {lon_min} to {lon_max}, "
                    f"Latitude: {lat_min} to {lat_max}"
                )

            if depth < 0:
                raise ValueError("Depth cannot be negative")

            point = ds[["UVEL", "VVEL"]].sel(
                LON=longitude,
                LAT=latitude,
                DEPTH=depth,
                method="nearest",
            )

            selected_depth = float(point.DEPTH.values)
            selected_lon = float(point.LON.values)
            selected_lat = float(point.LAT.values)

            timestamp = np.datetime_as_string(
                np.datetime64(
                    point.TIME.isel(TIME=forecast_step).values
                ),
                unit="s",
            )

            result = {
                "requested_coordinates": {
                    "longitude": longitude,
                    "latitude": latitude,
                },
                "grid_coordinates": {
                    "longitude": selected_lon,
                    "latitude": selected_lat,
                },
                "requested_depth_m": depth,
                "grid_depth_m": selected_depth,
                "forecast_step": forecast_step,
                "forecast_time": timestamp,
                "source": dataset_url,
                "data": {},
            }

            values = {}

            for variable in SUPPORTED_VARIABLES:
                raw_value = point[variable].isel(
                    TIME=forecast_step
                ).values

                value = float(raw_value)

                if not np.isfinite(value) or value <= -1e30:
                    value = None

                values[variable] = value

                result["data"][variable] = {
                    "name": SUPPORTED_VARIABLES[variable]["name"],
                    "unit": SUPPORTED_VARIABLES[variable]["unit"],
                    "value": value,
                }

            u = values["UVEL"]
            v = values["VVEL"]

            if u is not None and v is not None:
                speed = float(np.sqrt(u**2 + v**2))
                direction = float(
                    (np.degrees(np.arctan2(u, v)) + 360) % 360
                )
            else:
                speed = None
                direction = None

            result["data"]["CURRENT_SPEED"] = {
                "name": "Current speed",
                "unit": "m/s",
                "value": speed,
            }

            result["data"]["CURRENT_DIRECTION"] = {
                "name": "Current direction (towards)",
                "unit": "degrees",
                "value": direction,
            }

        finally:
            ds.close()

        _point_cache[cache_key] = (time.monotonic(), result)
        _point_cache.move_to_end(cache_key)

        while len(_point_cache) > POINT_CACHE_MAX_SIZE:
            _point_cache.popitem(last=False)

        return deepcopy(result)

    def get_point_time_series(
        self,
        longitude: float,
        latitude: float,
        depth: float = 0,
    ) -> dict:

        dataset_url = self.discover_latest_dataset()
        ds = xr.open_dataset(dataset_url, engine="netcdf4")

        try:
            lon_min = float(ds.LON.min().values)
            lon_max = float(ds.LON.max().values)
            lat_min = float(ds.LAT.min().values)
            lat_max = float(ds.LAT.max().values)

            if not (
                lon_min <= longitude <= lon_max
                and lat_min <= latitude <= lat_max
            ):
                raise ValueError(
                    "Coordinates outside HYCOM dataset bounds. "
                    f"Longitude: {lon_min} to {lon_max}, "
                    f"Latitude: {lat_min} to {lat_max}"
                )

            if depth < 0 or depth > 500:
                raise ValueError("Depth must be between 0 and 500 metres")

            point = ds[["UVEL", "VVEL"]].sel(
                LON=longitude,
                LAT=latitude,
                DEPTH=depth,
                method="nearest",
            )

            timestamps = [
                np.datetime_as_string(np.datetime64(value), unit="s")
                for value in point.TIME.values
            ]

            u_values = np.asarray(point["UVEL"].values, dtype=float)
            v_values = np.asarray(point["VVEL"].values, dtype=float)

            records = []

            for index, (u, v) in enumerate(zip(u_values, v_values)):
                u = float(u) if np.isfinite(u) and u > -1e30 else None
                v = float(v) if np.isfinite(v) and v > -1e30 else None

                if u is not None and v is not None:
                    speed = float(np.sqrt(u**2 + v**2))
                    direction = float(
                        (np.degrees(np.arctan2(u, v)) + 360) % 360
                    )
                else:
                    speed = None
                    direction = None

                records.append({
                    "forecast_step": index,
                    "forecast_time": timestamps[index],
                    "data": {
                        "UVEL": {
                            "name": SUPPORTED_VARIABLES["UVEL"]["name"],
                            "unit": "m/s",
                            "value": u,
                        },
                        "VVEL": {
                            "name": SUPPORTED_VARIABLES["VVEL"]["name"],
                            "unit": "m/s",
                            "value": v,
                        },
                        "CURRENT_SPEED": {
                            "name": "Current speed",
                            "unit": "m/s",
                            "value": speed,
                        },
                        "CURRENT_DIRECTION": {
                            "name": "Current direction (towards)",
                            "unit": "degrees",
                            "value": direction,
                        },
                    },
                })

            return {
                "source": dataset_url,
                "requested_coordinates": {
                    "longitude": longitude,
                    "latitude": latitude,
                },
                "grid_coordinates": {
                    "longitude": float(point.LON.values),
                    "latitude": float(point.LAT.values),
                },
                "requested_depth_m": depth,
                "grid_depth_m": float(point.DEPTH.values),
                "total_steps": len(records),
                "forecast_records": records,
            }

        finally:
            ds.close()
