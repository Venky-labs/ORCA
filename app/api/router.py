from fastapi import APIRouter

from app.api.v1.pfz import router as pfz_router
from app.modules.sst.router import router as sst_router
from app.modules.chl.router import router as chl_router
from app.modules.osf.router import router as osf_router

api_router = APIRouter()

api_router.include_router(pfz_router)
api_router.include_router(sst_router)
api_router.include_router(chl_router)
api_router.include_router(osf_router)
