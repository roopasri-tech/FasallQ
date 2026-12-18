"""Market risk analysis schemas."""

from typing import List
from pydantic import BaseModel


class RiskAnalysisItem(BaseModel):
    crop_id: int
    crop_name: str
    category: str
    risk_level: str  # Low | Medium | High
    risk_score: float  # 0-100
    price_volatility_pct: float
    supply_pressure_ratio: float
    avg_demand_index: float
    seasonal_swing_pct: float
    oversupply_status: str
    explanation: str
    mitigation_tips: List[str]
    suggested_alternatives: List[str]
    data_source: str


class RiskOverviewResponse(BaseModel):
    items: List[RiskAnalysisItem]
    low_risk_count: int
    medium_risk_count: int
    high_risk_count: int
    disclaimer: str
