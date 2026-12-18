"""Profit calculation saved record model."""

from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class ProfitCalculation(Base):
    __tablename__ = "profit_calculations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    crop_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("crops.id", ondelete="SET NULL"), nullable=True
    )
    crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    land_area_acres: Mapped[float] = mapped_column(Float, nullable=False)
    seed_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fertilizer_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    pesticide_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    labor_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    irrigation_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    machinery_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    other_cost_inr: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    total_cost_inr: Mapped[float] = mapped_column(Float, nullable=False)
    expected_yield_quintals: Mapped[float] = mapped_column(Float, nullable=False)
    expected_price_per_quintal_inr: Mapped[float] = mapped_column(Float, nullable=False)
    expected_revenue_inr: Mapped[float] = mapped_column(Float, nullable=False)
    expected_profit_inr: Mapped[float] = mapped_column(Float, nullable=False)
    profit_per_acre_inr: Mapped[float] = mapped_column(Float, nullable=False)
    roi_percent: Mapped[float] = mapped_column(Float, nullable=False)
    expense_breakdown_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    user = relationship("User", back_populates="profit_calculations")
