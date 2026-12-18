"""Admin dashboard and audit log schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class AdminMetricsResponse(BaseModel):
    total_users: int
    total_farmers: int
    total_admins: int
    total_crops: int
    total_markets: int
    total_market_prices: int
    total_market_arrivals: int
    total_recommendations: int
    total_profit_calculations: int
    total_datasets: int
    data_source_notice: str


class AuditLogResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    user_email: Optional[str] = None
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminUserSummary(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminOverviewResponse(BaseModel):
    metrics: AdminMetricsResponse
    recent_logs: List[AuditLogResponse]
    recent_users: List[AdminUserSummary]
