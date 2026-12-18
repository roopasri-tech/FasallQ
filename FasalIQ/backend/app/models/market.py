"""Market, historical price, and arrival models."""

from datetime import date, datetime, timezone
from typing import Optional
from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Market(Base):
    __tablename__ = "markets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    district: Mapped[str] = mapped_column(String(120), nullable=False)
    state: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    market_type: Mapped[str] = mapped_column(String(50), nullable=False, default="APMC Mandi")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    prices = relationship("MarketPrice", back_populates="market", cascade="all, delete-orphan")
    arrivals = relationship("MarketArrival", back_populates="market", cascade="all, delete-orphan")


class MarketPrice(Base):
    __tablename__ = "market_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    crop_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    market_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("markets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    price_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    season: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    min_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    max_price_inr: Mapped[float] = mapped_column(Float, nullable=False)
    modal_price_inr: Mapped[float] = mapped_column(Float, nullable=False)  # INR per quintal
    demand_index: Mapped[float] = mapped_column(Float, nullable=False, default=50.0)  # 0-100
    data_source: Mapped[str] = mapped_column(
        String(60), nullable=False, default="SAMPLE_DEMO_DATA"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    crop = relationship("Crop", back_populates="market_prices")
    market = relationship("Market", back_populates="prices")


class MarketArrival(Base):
    __tablename__ = "market_arrivals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    crop_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False, index=True
    )
    market_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("markets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    arrival_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    season: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    arrival_tonnes: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_demand_tonnes: Mapped[float] = mapped_column(Float, nullable=False)
    supply_pressure_ratio: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    data_source: Mapped[str] = mapped_column(
        String(60), nullable=False, default="SAMPLE_DEMO_DATA"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    crop = relationship("Crop", back_populates="market_arrivals")
    market = relationship("Market", back_populates="arrivals")
