"""Profit calculation and cross-crop profitability comparison service."""

from typing import Dict, List
from sqlalchemy.orm import Session

from app.models import Crop, ProfitCalculation
from app.schemas.profit import ProfitCalculateRequest
from app.services.market_service import compute_crop_market_snapshot


def calculate_profit_metrics(payload: ProfitCalculateRequest) -> Dict:
    """Compute transparent cost, revenue, profit, ROI, and break-even price."""
    breakdown = {
        "Seeds": round(payload.seed_cost_inr, 2),
        "Fertilizers": round(payload.fertilizer_cost_inr, 2),
        "Pesticides": round(payload.pesticide_cost_inr, 2),
        "Labor": round(payload.labor_cost_inr, 2),
        "Irrigation": round(payload.irrigation_cost_inr, 2),
        "Machinery": round(payload.machinery_cost_inr, 2),
        "Other": round(payload.other_cost_inr, 2),
    }
    total_cost = round(sum(breakdown.values()), 2)
    expected_revenue = round(
        payload.expected_yield_quintals * payload.expected_price_per_quintal_inr, 2
    )
    expected_profit = round(expected_revenue - total_cost, 2)
    profit_per_acre = round(expected_profit / payload.land_area_acres, 2)
    roi_percent = round((expected_profit / total_cost) * 100, 2) if total_cost > 0 else 0.0
    breakeven_price = (
        round(total_cost / payload.expected_yield_quintals, 2)
        if payload.expected_yield_quintals > 0
        else 0.0
    )

    return {
        "total_cost_inr": total_cost,
        "expected_revenue_inr": expected_revenue,
        "expected_profit_inr": expected_profit,
        "profit_per_acre_inr": profit_per_acre,
        "roi_percent": roi_percent,
        "breakeven_price_per_quintal_inr": breakeven_price,
        "expense_breakdown": breakdown,
    }


def save_profit_calculation(
    db: Session, user_id: int, payload: ProfitCalculateRequest, metrics: Dict
) -> ProfitCalculation:
    """Persist a profit calculation to PostgreSQL/SQLite."""
    record = ProfitCalculation(
        user_id=user_id,
        crop_id=payload.crop_id,
        crop_name=payload.crop_name,
        land_area_acres=payload.land_area_acres,
        seed_cost_inr=payload.seed_cost_inr,
        fertilizer_cost_inr=payload.fertilizer_cost_inr,
        pesticide_cost_inr=payload.pesticide_cost_inr,
        labor_cost_inr=payload.labor_cost_inr,
        irrigation_cost_inr=payload.irrigation_cost_inr,
        machinery_cost_inr=payload.machinery_cost_inr,
        other_cost_inr=payload.other_cost_inr,
        total_cost_inr=metrics["total_cost_inr"],
        expected_yield_quintals=payload.expected_yield_quintals,
        expected_price_per_quintal_inr=payload.expected_price_per_quintal_inr,
        expected_revenue_inr=metrics["expected_revenue_inr"],
        expected_profit_inr=metrics["expected_profit_inr"],
        profit_per_acre_inr=metrics["profit_per_acre_inr"],
        roi_percent=metrics["roi_percent"],
        expense_breakdown_json=metrics["expense_breakdown"],
        notes=payload.notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def compare_crop_profitability(db: Session, land_area_acres: float) -> List[Dict]:
    """Compare estimated profitability across all active crops for a given farm size."""
    crops = db.query(Crop).filter(Crop.is_active.is_(True)).all()
    items = []
    for crop in crops:
        snap = compute_crop_market_snapshot(db, crop.id)
        est_cost = round(crop.avg_cost_per_acre_inr * land_area_acres, 2)
        est_yield = crop.avg_yield_quintal_per_acre * land_area_acres
        est_price = snap["expected_price_inr"]
        est_revenue = round(est_yield * est_price, 2)
        est_profit = round(est_revenue - est_cost, 2)
        roi = round((est_profit / est_cost) * 100, 2) if est_cost > 0 else 0.0
        items.append(
            {
                "crop_id": crop.id,
                "crop_name": crop.name,
                "category": crop.category,
                "estimated_cost_inr": est_cost,
                "expected_revenue_inr": est_revenue,
                "expected_profit_inr": est_profit,
                "profit_per_acre_inr": round(est_profit / land_area_acres, 2),
                "roi_percent": roi,
            }
        )
    items.sort(key=lambda x: x["expected_profit_inr"], reverse=True)
    return items
