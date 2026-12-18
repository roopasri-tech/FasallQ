"""Farmer profile and farm detail schemas."""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class FarmerProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=20)
    village: Optional[str] = Field(default=None, max_length=120)
    district: Optional[str] = Field(default=None, max_length=120)
    state: Optional[str] = Field(default=None, max_length=100)
    preferred_language: Optional[str] = Field(default="English", max_length=30)
    experience_years: Optional[int] = Field(default=0, ge=0, le=80)
    farming_type: Optional[str] = Field(default="Conventional", max_length=50)
    bio: Optional[str] = Field(default=None, max_length=600)


class FarmerProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    village: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    preferred_language: str
    experience_years: int
    farming_type: str
    bio: Optional[str] = None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FarmDetailCreate(BaseModel):
    farm_name: str = Field(..., min_length=2, max_length=120)
    location: str = Field(..., min_length=2, max_length=180)
    state: str = Field(..., min_length=2, max_length=100)
    land_area_acres: float = Field(..., gt=0, le=5000)
    soil_type: str = Field(..., min_length=2, max_length=50)
    soil_ph: Optional[float] = Field(default=None, ge=3.0, le=10.0)
    water_availability: str = Field(..., pattern="^(Low|Medium|High)$")
    irrigation_source: str = Field(default="Borewell", max_length=60)
    default_budget_inr: Optional[float] = Field(default=None, ge=0)
    previous_crop: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = Field(default=None, max_length=600)


class FarmDetailUpdate(BaseModel):
    farm_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    location: Optional[str] = Field(default=None, min_length=2, max_length=180)
    state: Optional[str] = Field(default=None, min_length=2, max_length=100)
    land_area_acres: Optional[float] = Field(default=None, gt=0, le=5000)
    soil_type: Optional[str] = Field(default=None, min_length=2, max_length=50)
    soil_ph: Optional[float] = Field(default=None, ge=3.0, le=10.0)
    water_availability: Optional[str] = Field(default=None, pattern="^(Low|Medium|High)$")
    irrigation_source: Optional[str] = Field(default=None, max_length=60)
    default_budget_inr: Optional[float] = Field(default=None, ge=0)
    previous_crop: Optional[str] = Field(default=None, max_length=100)
    notes: Optional[str] = Field(default=None, max_length=600)


class FarmDetailResponse(BaseModel):
    id: int
    user_id: int
    farm_name: str
    location: str
    state: str
    land_area_acres: float
    soil_type: str
    soil_ph: Optional[float] = None
    water_availability: str
    irrigation_source: str
    default_budget_inr: Optional[float] = None
    previous_crop: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
