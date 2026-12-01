import logging
from datetime import datetime, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.ingestion.orchestrator import refresh_chl

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

chl_refresh_status = {
    "status": "idle",
    "last_attempt": None,
    "last_success": None,
    "last_error": None,
    "last_result": None,
}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


async def chl_refresh_job():
    chl_refresh_status["last_attempt"] = utc_now()
    chl_refresh_status["status"] = "running"
    chl_refresh_status["last_error"] = None
    chl_refresh_status["last_result"] = None

    try:
        result = await refresh_chl()

        chl_refresh_status["status"] = "success"
        chl_refresh_status["last_success"] = utc_now()
        chl_refresh_status["last_result"] = result
        chl_refresh_status["last_error"] = None

        logger.info("CHL refresh completed: %s", result)

    except Exception as exc:
        chl_refresh_status["status"] = "failed"
        chl_refresh_status["last_error"] = str(exc)

        logger.exception("Scheduled CHL refresh failed")


def start_scheduler():
    if scheduler.running:
        return

    scheduler.add_job(
        chl_refresh_job,
        trigger=IntervalTrigger(hours=6),
        id="chl_refresh",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )

    scheduler.start()
    logger.info("ORCA ingestion scheduler started")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("ORCA ingestion scheduler stopped")
