"""FasalIQ FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import setup_logging
from app.database.init_db import init_db

setup_logging(debug=settings.DEBUG)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup & shutdown lifecycle hooks."""
    logger.info("Starting %s (%s)...", settings.APP_NAME, settings.ENVIRONMENT)
    if settings.is_production and "dev-only-insecure" in settings.SECRET_KEY:
        logger.warning(
            "SECURITY WARNING: Default SECRET_KEY detected in production! Set SECRET_KEY env var."
        )
    try:
        init_db()
    except Exception as exc:
        logger.warning("Database auto-init skipped/failed at startup: %s", exc)
    yield
    logger.info("Shutting down %s.", settings.APP_NAME)


def create_app() -> FastAPI:
    app = FastAPI(
        title="FasalIQ API",
        version=settings.APP_VERSION,
        description=(
            "AI-Powered Market Intelligence and Sustainable Crop Planning System.\n\n"
            "**Transparency Notice:** Default market prices and arrivals are clearly labeled "
            "`SAMPLE_DEMO_DATA` for academic demonstration and can be replaced with verified "
            "CSV datasets or AGMARKNET API feeds. Predictions are analytical estimates, not "
            "guaranteed future outcomes."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/", tags=["Root"])
    def root():
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "docs": "/docs",
            "health": f"{settings.API_V1_PREFIX}/health",
            "data_source_label": settings.DATA_SOURCE_LABEL,
        }

    return app


app = create_app()
