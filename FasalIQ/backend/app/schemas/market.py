"""Market intelligence, price trends, and arrival schemas."""

from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class MarketCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    district: str = Field(..., min_length=2, max_length=120)
    state: str = Field(..., min_length=2, max_length=100)
    market_type: str = Field(default="APMC Mandi", max_length=50)


class MarketResponse(BaseModel):
    id: int
    name: str
    district: str
    state: str
    market_type: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class MarketPriceCreate(BaseModel):
    crop_id: int
    market_id: int
    price_date: date
    season: str = Field(..., min_length=2, max_length=30)
    min_price_inr: float = Field(..., gt=0)
    max_price_inr: float = Field(..., gt=0)
    modal_price_inr: float = Field(..., gt=0)
    demand_index: float = Field(default=55.0, ge=0, le=100)
    data_source: str = Field(default="ADMIN_MANUAL_ENTRY", max_length=60)


class MarketPriceResponse(BaseModel):
    id: int
    crop_id: int
    crop_name: Optional[str] = None
    market_id: int
    market_name: Optional[str] = None
    state: Optional[str] = None
    price_date: date
    season: str
    min_price_inr: float
    max_price_inr: float
    modal_price_inr: float
    demand_index: float
    data_source: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MarketArrivalCreate(BaseModel):
    crop_id: int
    market_id: int
    arrival_date: date
    season: str = Field(..., min_length=2, max_length=30)
    arrival_tonnes: float = Field(..., ge=0)
    estimated_demand_tonnes: float = Field(..., gt=0)
    data_source: str = Field(default="ADMIN_MANUAL_ENTRY", max_length=60)


class MarketArrivalResponse(BaseModel):
    id: int
    crop_id: int
    crop_name: Optional[str] = None
    market_id: int
    market_name: Optional[str] = None
    state: Optional[str] = None
    arrival_date: date
    season: str
    arrival_tonnes: float
    estimated_demand_tonnes: float
    supply_pressure_ratio: Optional[float] = None
    data_source: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedMarketPrices(BaseModel):
    items: List[MarketPriceResponse]
    total: int
    page: int
    page_size: int
    data_label: str = "SAMPLE_DEMO_DATA"


class MarketSummaryItem(BaseModel):
    crop_id: int
    crop_name: str
    category: str
    avg_modal_price_inr: float
    latest_modal_price_inr: float
    min_price_inr: float
    max_price_inr: float
    price_change_pct: float
    avg_demand_index: float
    total_arrival_tonnes: float
    total_demand_tonnes: float
    supply_status: str
    oversupply_risk: str
    data_source: str
