from fastapi import FastAPI

from app.api.router import api_router

app = FastAPI(
    title="ORCA Marine Intelligence API",
    description="Marine ecosystem data and intelligence services",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    return {"application": "ORCA", "status": "running"}
