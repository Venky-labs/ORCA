from fastapi import APIRouter

from app.api.v1.pfz import router as pfz_router
from app.modules.sst.router import router as sst_router
from app.modules.chl.router import router as chl_router
from app.modules.osf.router import router as osf_router
from app.modules.currents.router import router as currents_router

api_router = APIRouter()

api_router.include_router(pfz_router)
api_router.include_router(sst_router)
api_router.include_router(chl_router)
api_router.include_router(osf_router)

api_router.include_router(currents_router)

from app.modules.weather.router import router as weather_router

api_router.include_router(weather_router)
