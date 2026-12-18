"""Health-check and system metadata endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db
from app.ml.predictor import predictor
from app.services.agmarknet_adapter import is_agmarknet_configured

router = APIRouter(tags=["Health"])


@router.get("/health", summary="API and Database Health Check")
def health_check(db: Session = Depends(get_db)):
    """Used by Render health checks and monitoring."""
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    return {
        "status": "ok" if db_status == "connected" else "degraded",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "database": db_status,
        "ml_model_version": predictor.model_version,
        "data_source_label": settings.DATA_SOURCE_LABEL,
        "agmarknet_live_configured": is_agmarknet_configured(),
    }
