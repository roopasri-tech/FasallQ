"""AI crop recommendation schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class RecommendationRequest(BaseModel):
    location: str = Field(..., min_length=2, max_length=150)
    land_area_acres: float = Field(..., gt=0, le=5000)
    soil_type: str = Field(..., min_length=2, max_length=50)
    soil_ph: Optional[float] = Field(default=None, ge=3.0, le=10.0)
    water_availability: str = Field(..., pattern="^(Low|Medium|High)$")
    budget_inr: float = Field(..., gt=0)
    season: str = Field(..., pattern="^(Kharif|Rabi|Zaid|Annual)$")
    crop_preferences: Optional[str] = Field(default=None, max_length=300)


class RecommendedCropItem(BaseModel):
    rank: int
    crop_id: int
    crop_name: str
    category: str
    suitability_score: float
    ml_probability_pct: float
    sustainability_score: float
    duration_days: int
    expected_yield_quintals: float
    expected_yield_per_acre: float
    estimated_cost_inr: float
    expected_market_price_inr: float
    expected_revenue_inr: float
    expected_profit_inr: float
    profit_per_acre_inr: float
    roi_percent: float
    water_requirement: str
    market_demand: str
    supply_level: str
    oversupply_risk: str
    explanation: str
    within_budget: bool


class RecommendationResponse(BaseModel):
    id: int
    location: str
    land_area_acres: float
    soil_type: str
    soil_ph: Optional[float] = None
    water_availability: str
    budget_inr: float
    season: str
    crop_preferences: Optional[str] = None
    top_crop_name: str
    model_version: str
    recommendations: List[RecommendedCropItem]
    data_disclaimer: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, protected_namespaces=())
