"""Profit calculator schemas."""

from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ProfitCalculateRequest(BaseModel):
    crop_id: Optional[int] = None
    crop_name: str = Field(..., min_length=2, max_length=100)
    land_area_acres: float = Field(..., gt=0, le=5000)
    seed_cost_inr: float = Field(default=0.0, ge=0)
    fertilizer_cost_inr: float = Field(default=0.0, ge=0)
    pesticide_cost_inr: float = Field(default=0.0, ge=0)
    labor_cost_inr: float = Field(default=0.0, ge=0)
    irrigation_cost_inr: float = Field(default=0.0, ge=0)
    machinery_cost_inr: float = Field(default=0.0, ge=0)
    other_cost_inr: float = Field(default=0.0, ge=0)
    expected_yield_quintals: float = Field(..., gt=0)
    expected_price_per_quintal_inr: float = Field(..., gt=0)
    notes: Optional[str] = Field(default=None, max_length=600)
    save: bool = True


class ProfitCalculationResponse(BaseModel):
    id: Optional[int] = None
    crop_id: Optional[int] = None
    crop_name: str
    land_area_acres: float
    seed_cost_inr: float
    fertilizer_cost_inr: float
    pesticide_cost_inr: float
    labor_cost_inr: float
    irrigation_cost_inr: float
    machinery_cost_inr: float
    other_cost_inr: float
    total_cost_inr: float
    expected_yield_quintals: float
    expected_price_per_quintal_inr: float
    expected_revenue_inr: float
    expected_profit_inr: float
    profit_per_acre_inr: float
    roi_percent: float
    breakeven_price_per_quintal_inr: float
    expense_breakdown: Dict[str, float]
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class CropProfitComparisonItem(BaseModel):
    crop_id: int
    crop_name: str
    category: str
    estimated_cost_inr: float
    expected_revenue_inr: float
    expected_profit_inr: float
    profit_per_acre_inr: float
    roi_percent: float


class CropProfitComparisonResponse(BaseModel):
    land_area_acres: float
    items: List[CropProfitComparisonItem]
    disclaimer: str
