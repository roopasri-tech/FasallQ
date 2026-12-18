"""Crop master catalog model."""

from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Crop(Base):
    __tablename__ = "crops"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    seasons: Mapped[str] = mapped_column(String(120), nullable=False)  # comma-separated: Kharif,Rabi
    suitable_soils: Mapped[str] = mapped_column(String(200), nullable=False)  # comma-separated
    ideal_ph_min: Mapped[float] = mapped_column(Float, nullable=False, default=5.5)
    ideal_ph_max: Mapped[float] = mapped_column(Float, nullable=False, default=7.5)
    water_requirement: Mapped[str] = mapped_column(String(30), nullable=False)  # Low | Medium | High
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False, default=120)
    avg_yield_quintal_per_acre: Mapped[float] = mapped_column(Float, nullable=False)
    avg_cost_per_acre_inr: Mapped[float] = mapped_column(Float, nullable=False)
    baseline_price_per_quintal_inr: Mapped[float] = mapped_column(Float, nullable=False)
    sustainability_score: Mapped[float] = mapped_column(Float, nullable=False, default=7.0)  # 1-10
    suitable_states: Mapped[str] = mapped_column(String(300), nullable=False, default="All")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    market_prices = relationship("MarketPrice", back_populates="crop", cascade="all, delete-orphan")
    market_arrivals = relationship("MarketArrival", back_populates="crop", cascade="all, delete-orphan")
