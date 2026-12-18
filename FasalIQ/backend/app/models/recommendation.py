"""Crop recommendation history model."""

from datetime import datetime, timezone
from typing import Any, List, Optional
from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class CropRecommendation(Base):
    __tablename__ = "crop_recommendations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    land_area_acres: Mapped[float] = mapped_column(Float, nullable=False)
    soil_type: Mapped[str] = mapped_column(String(50), nullable=False)
    soil_ph: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    water_availability: Mapped[str] = mapped_column(String(30), nullable=False)
    budget_inr: Mapped[float] = mapped_column(Float, nullable=False)
    season: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    crop_preferences: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    top_crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[str] = mapped_column(String(60), nullable=False, default="hybrid-rf-v1")
    recommendations_json: Mapped[List[dict[str, Any]]] = mapped_column(JSON, nullable=False)
    data_disclaimer: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="Estimates generated from sample demonstration data and agronomic rules; not guaranteed future outcomes.",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    user = relationship("User", back_populates="recommendations")
