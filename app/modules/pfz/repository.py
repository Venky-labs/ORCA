from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.pfz.models import PFZFeature


def upsert_pfz_features(session: Session, records: list[dict]) -> int:
    if not records:
        return 0

    stmt = insert(PFZFeature).values(records)

    stmt = stmt.on_conflict_do_update(
        index_elements=[PFZFeature.uid],
        set_={
            "source_feature_id": stmt.excluded.source_feature_id,
            "state_name": stmt.excluded.state_name,
            "year": stmt.excluded.year,
            "julian_day": stmt.excluded.julian_day,
            "serial_number": stmt.excluded.serial_number,
            "sector_boundary": stmt.excluded.sector_boundary,
            "length": stmt.excluded.length,
            "geometry": stmt.excluded.geometry,
            "raw_properties": stmt.excluded.raw_properties,
            "fetched_at": func.now(),
        },
    )

    session.execute(stmt)
    session.commit()

    return len(records)


def get_pfz_features(
    session: Session,
    state_name: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    stmt = select(PFZFeature).order_by(PFZFeature.id.desc())

    if state_name:
        stmt = stmt.where(PFZFeature.state_name.ilike(state_name))

    stmt = stmt.limit(limit).offset(offset)

    return list(session.scalars(stmt).all())


def count_pfz_features(
    session: Session,
    state_name: str | None = None,
) -> int:
    stmt = select(func.count()).select_from(PFZFeature)

    if state_name:
        stmt = stmt.where(PFZFeature.state_name.ilike(state_name))

    return session.scalar(stmt) or 0


def get_pfz_feature_by_uid(session: Session, uid: str):
    stmt = select(PFZFeature).where(PFZFeature.uid == uid)
    return session.scalar(stmt)
