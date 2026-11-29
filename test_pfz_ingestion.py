import asyncio

from app.infrastructure.database.connection import SessionLocal
from app.modules.pfz.service import ingest_pfz_data
from app.modules.pfz.models import PFZFeature
from sqlalchemy import func, select


async def main():
    session = SessionLocal()

    try:
        result = await ingest_pfz_data(session)
        total = session.scalar(select(func.count()).select_from(PFZFeature))
        unique_uids = session.scalar(
            select(func.count(func.distinct(PFZFeature.uid)))
        )

        print("Ingestion result:", result)
        print("Database total:", total)
        print("Unique UIDs:", unique_uids)

    finally:
        session.close()


if __name__ == "__main__":
    asyncio.run(main())
