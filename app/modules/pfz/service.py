from sqlalchemy.orm import Session
from geoalchemy2.shape import to_shape

from app.modules.pfz.ingestion.incois_client import fetch_pfz_geojson
from app.modules.pfz.ingestion.normalizer import normalize_pfz_collection
from app.modules.pfz.repository import (
    upsert_pfz_features,
    get_pfz_features,
    count_pfz_features,
    get_pfz_feature_by_uid,
)


async def ingest_pfz_data(session: Session) -> dict:
    geojson = await fetch_pfz_geojson()
    records = normalize_pfz_collection(geojson)

    try:
        stored_count = upsert_pfz_features(session, records)
    except Exception:
        session.rollback()
        raise

    return {
        "source": "INCOIS",
        "fetched_count": len(geojson["features"]),
        "processed_count": len(records),
        "stored_count": stored_count,
        "status": "success",
    }


def serialize_pfz_feature(feature) -> dict:
    return {
        "uid": feature.uid,
        "source_feature_id": feature.source_feature_id,
        "state_name": feature.state_name,
        "year": feature.year,
        "julian_day": feature.julian_day,
        "serial_number": feature.serial_number,
        "sector_boundary": feature.sector_boundary,
        "length": feature.length,
        "geometry": to_shape(feature.geometry).__geo_interface__,
        "raw_properties": feature.raw_properties,
        "fetched_at": feature.fetched_at,
    }


def list_pfz_data(
    session: Session,
    state_name: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> dict:
    features = get_pfz_features(session, state_name, limit, offset)
    total = count_pfz_features(session, state_name)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "features": [serialize_pfz_feature(f) for f in features],
    }


def get_pfz_data_by_uid(session: Session, uid: str):
    feature = get_pfz_feature_by_uid(session, uid)

    if feature is None:
        return None

    return serialize_pfz_feature(feature)
