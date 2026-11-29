
from typing import Any

from geoalchemy2.shape import from_shape
from shapely.geometry import shape


def normalize_pfz_feature(feature: dict[str, Any]) -> dict[str, Any]:
    properties = feature.get("properties") or {}
    geometry_data = feature.get("geometry")

    uid = properties.get("UID")
    if uid is None:
        raise ValueError("PFZ feature missing UID")

    if geometry_data is None:
        raise ValueError(f"PFZ feature {uid} has no geometry")

    geom = shape(geometry_data)

    if geom.geom_type != "MultiLineString":
        raise ValueError(
            f"PFZ feature {uid}: expected MultiLineString, got {geom.geom_type}"
        )

    if geom.is_empty or not geom.is_valid:
        raise ValueError(f"PFZ feature {uid} has invalid geometry")

    return {
        "uid": str(uid),
        "source_feature_id": str(feature.get("id")) if feature.get("id") else None,
        "state_name": properties.get("State_Name"),
        "year": int(properties["Year"]) if properties.get("Year") is not None else None,
        "julian_day": (
            int(properties["Julian_day"])
            if properties.get("Julian_day") is not None
            else None
        ),
        "serial_number": str(properties["Sno"]) if properties.get("Sno") is not None else None,
        "sector_boundary": (
            str(properties["SECTORBOUN"])
            if properties.get("SECTORBOUN") is not None
            else None
        ),
        "length": float(properties["Length"]) if properties.get("Length") is not None else None,
        "geometry": from_shape(geom, srid=4326),
        "raw_properties": properties,
    }


def normalize_pfz_collection(data: dict[str, Any]) -> list[dict[str, Any]]:
    if data.get("type") != "FeatureCollection":
        raise ValueError("Expected GeoJSON FeatureCollection")

    features = data.get("features", [])

    return [normalize_pfz_feature(feature) for feature in features]
