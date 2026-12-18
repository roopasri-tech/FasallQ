"""Crop CRUD schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CropBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    category: str = Field(..., min_length=2, max_length=60)
    seasons: str = Field(..., min_length=2, max_length=120)
    suitable_soils: str = Field(..., min_length=2, max_length=200)
    ideal_ph_min: float = Field(default=5.5, ge=3.0, le=10.0)
    ideal_ph_max: float = Field(default=7.5, ge=3.0, le=10.0)
    water_requirement: str = Field(..., pattern="^(Low|Medium|High)$")
    duration_days: int = Field(default=120, ge=30, le=730)
    avg_yield_quintal_per_acre: float = Field(..., gt=0)
    avg_cost_per_acre_inr: float = Field(..., gt=0)
    baseline_price_per_quintal_inr: float = Field(..., gt=0)
    sustainability_score: float = Field(default=7.0, ge=1.0, le=10.0)
    suitable_states: str = Field(default="All", max_length=300)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_active: bool = True


class CropCreate(CropBase):
    pass


class CropUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    category: Optional[str] = Field(default=None, min_length=2, max_length=60)
    seasons: Optional[str] = Field(default=None, min_length=2, max_length=120)
    suitable_soils: Optional[str] = Field(default=None, min_length=2, max_length=200)
    ideal_ph_min: Optional[float] = Field(default=None, ge=3.0, le=10.0)
    ideal_ph_max: Optional[float] = Field(default=None, ge=3.0, le=10.0)
    water_requirement: Optional[str] = Field(default=None, pattern="^(Low|Medium|High)$")
    duration_days: Optional[int] = Field(default=None, ge=30, le=730)
    avg_yield_quintal_per_acre: Optional[float] = Field(default=None, gt=0)
    avg_cost_per_acre_inr: Optional[float] = Field(default=None, gt=0)
    baseline_price_per_quintal_inr: Optional[float] = Field(default=None, gt=0)
    sustainability_score: Optional[float] = Field(default=None, ge=1.0, le=10.0)
    suitable_states: Optional[str] = Field(default=None, max_length=300)
    description: Optional[str] = Field(default=None, max_length=1000)
    is_active: Optional[bool] = None


class CropResponse(CropBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
