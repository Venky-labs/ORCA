from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.ingestion.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="ORCA Marine Intelligence API",
    description="Marine ecosystem data and intelligence services",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    return {"application": "ORCA", "status": "running"}
