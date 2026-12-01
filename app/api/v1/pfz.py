from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.api.dependencies import get_db
from app.modules.pfz.schemas import (
    PFZListResponse,
    PFZFeatureResponse,
    PFZIngestionResponse,
)
from app.modules.pfz.service import (
    list_pfz_data,
    get_pfz_data_by_uid,
    ingest_pfz_data,
)

router = APIRouter(prefix="/pfz", tags=["PFZ"])


@router.get("/health")
def pfz_health(session: Session = Depends(get_db)):
    try:
        session.execute(text("SELECT 1"))
        return {"module": "PFZ", "database": "connected", "status": "healthy"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="PFZ database unavailable",
        )


@router.get("", response_model=PFZListResponse)
def list_features(
    state_name: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_db),
):
    return list_pfz_data(session, state_name, limit, offset)


@router.get("/{uid}", response_model=PFZFeatureResponse)
def get_feature(
    uid: str,
    session: Session = Depends(get_db),
):
    feature = get_pfz_data_by_uid(session, uid)

    if feature is None:
        raise HTTPException(status_code=404, detail="PFZ feature not found")

    return feature


@router.post("/ingest", response_model=PFZIngestionResponse)
async def ingest_features(session: Session = Depends(get_db)):
    try:
        return await ingest_pfz_data(session)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="PFZ ingestion failed",
        ) from exc
