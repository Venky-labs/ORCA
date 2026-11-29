from fastapi import APIRouter

from app.api.v1.pfz import router as pfz_router
from app.modules.sst.router import router as sst_router

api_router = APIRouter()

api_router.include_router(pfz_router)
api_router.include_router(sst_router)
