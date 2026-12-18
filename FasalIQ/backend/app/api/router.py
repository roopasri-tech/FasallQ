"""Root API router aggregating all FasalIQ route modules."""

from fastapi import APIRouter

from app.api.routes import (
    admin,
    auth,
    crops,
    datasets,
    farmers,
    health,
    markets,
    profit,
    recommendations,
    risk,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(farmers.router)
api_router.include_router(crops.router)
api_router.include_router(markets.router)
api_router.include_router(recommendations.router)
api_router.include_router(profit.router)
api_router.include_router(risk.router)
api_router.include_router(datasets.router)
api_router.include_router(admin.router)
