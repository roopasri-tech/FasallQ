"""Admin dashboard metrics, user listing, and audit log endpoints."""

from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database.session import get_db
from app.models import (
    AuditLog,
    Crop,
    CropRecommendation,
    Dataset,
    Market,
    MarketArrival,
    MarketPrice,
    ProfitCalculation,
    User,
)
from app.schemas.admin import (
    AdminMetricsResponse,
    AdminOverviewResponse,
    AdminUserSummary,
    AuditLogResponse,
)

router = APIRouter(prefix="/admin", tags=["Administration"])


@router.get("/overview", response_model=AdminOverviewResponse, summary="Admin dashboard overview metrics")
def admin_overview(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    metrics = AdminMetricsResponse(
        total_users=db.query(User).count(),
        total_farmers=db.query(User).filter(User.role == "farmer").count(),
        total_admins=db.query(User).filter(User.role == "admin").count(),
        total_crops=db.query(Crop).count(),
        total_markets=db.query(Market).count(),
        total_market_prices=db.query(MarketPrice).count(),
        total_market_arrivals=db.query(MarketArrival).count(),
        total_recommendations=db.query(CropRecommendation).count(),
        total_profit_calculations=db.query(ProfitCalculation).count(),
        total_datasets=db.query(Dataset).count(),
        data_source_notice="System defaults to clearly-labeled SAMPLE_DEMO_DATA until verified government/CSV feeds are imported.",
    )

    logs = (
        db.query(AuditLog, User.email)
        .outerjoin(User, AuditLog.user_id == User.id)
        .order_by(AuditLog.created_at.desc())
        .limit(15)
        .all()
    )
    recent_logs = [
        AuditLogResponse(
            id=l.id,
            user_id=l.user_id,
            user_email=email,
            action=l.action,
            resource_type=l.resource_type,
            resource_id=l.resource_id,
            details=l.details,
            created_at=l.created_at,
        )
        for l, email in logs
    ]

    users = db.query(User).order_by(User.created_at.desc()).limit(10).all()
    recent_users = [AdminUserSummary.model_validate(u) for u in users]

    return AdminOverviewResponse(
        metrics=metrics,
        recent_logs=recent_logs,
        recent_users=recent_users,
    )


@router.get("/audit-logs", response_model=List[AuditLogResponse], summary="List system audit logs (Admin)")
def list_audit_logs(
    limit: int = Query(default=50, ge=1, le=200),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AuditLog, User.email)
        .outerjoin(User, AuditLog.user_id == User.id)
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        AuditLogResponse(
            id=l.id,
            user_id=l.user_id,
            user_email=email,
            action=l.action,
            resource_type=l.resource_type,
            resource_id=l.resource_id,
            details=l.details,
            created_at=l.created_at,
        )
        for l, email in rows
    ]
