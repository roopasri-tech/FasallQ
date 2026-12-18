"""Profit calculator and profitability comparison endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import ProfitCalculation, User
from app.schemas.profit import (
    CropProfitComparisonResponse,
    ProfitCalculateRequest,
    ProfitCalculationResponse,
)
from app.services.profit_service import (
    calculate_profit_metrics,
    compare_crop_profitability,
    save_profit_calculation,
)

router = APIRouter(prefix="/profit", tags=["Profit Calculator"])


def _to_response(record: ProfitCalculation) -> ProfitCalculationResponse:
    breakeven = (
        round(record.total_cost_inr / record.expected_yield_quintals, 2)
        if record.expected_yield_quintals > 0
        else 0.0
    )
    breakdown = record.expense_breakdown_json or {
        "Seeds": record.seed_cost_inr,
        "Fertilizers": record.fertilizer_cost_inr,
        "Pesticides": record.pesticide_cost_inr,
        "Labor": record.labor_cost_inr,
        "Irrigation": record.irrigation_cost_inr,
        "Machinery": record.machinery_cost_inr,
        "Other": record.other_cost_inr,
    }
    return ProfitCalculationResponse(
        id=record.id,
        crop_id=record.crop_id,
        crop_name=record.crop_name,
        land_area_acres=record.land_area_acres,
        seed_cost_inr=record.seed_cost_inr,
        fertilizer_cost_inr=record.fertilizer_cost_inr,
        pesticide_cost_inr=record.pesticide_cost_inr,
        labor_cost_inr=record.labor_cost_inr,
        irrigation_cost_inr=record.irrigation_cost_inr,
        machinery_cost_inr=record.machinery_cost_inr,
        other_cost_inr=record.other_cost_inr,
        total_cost_inr=record.total_cost_inr,
        expected_yield_quintals=record.expected_yield_quintals,
        expected_price_per_quintal_inr=record.expected_price_per_quintal_inr,
        expected_revenue_inr=record.expected_revenue_inr,
        expected_profit_inr=record.expected_profit_inr,
        profit_per_acre_inr=record.profit_per_acre_inr,
        roi_percent=record.roi_percent,
        breakeven_price_per_quintal_inr=breakeven,
        expense_breakdown=breakdown,
        notes=record.notes,
        created_at=record.created_at,
    )


@router.post("/calculate", response_model=ProfitCalculationResponse, summary="Calculate and optionally save crop profit")
def calculate_profit(
    payload: ProfitCalculateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    metrics = calculate_profit_metrics(payload)
    if payload.save:
        saved = save_profit_calculation(db, current_user.id, payload, metrics)
        return _to_response(saved)

    return ProfitCalculationResponse(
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
        expected_yield_quintals=payload.expected_yield_quintals,
        expected_price_per_quintal_inr=payload.expected_price_per_quintal_inr,
        notes=payload.notes,
        **metrics,
    )


@router.get("/history", response_model=List[ProfitCalculationResponse], summary="List saved profit calculations")
def list_profit_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(ProfitCalculation)
        .filter(ProfitCalculation.user_id == current_user.id)
        .order_by(ProfitCalculation.created_at.desc())
        .all()
    )
    return [_to_response(r) for r in rows]


@router.delete("/history/{calc_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete saved profit calculation")
def delete_profit_calculation(
    calc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.query(ProfitCalculation).filter(ProfitCalculation.id == calc_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calculation not found.")
    if record.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized.")
    db.delete(record)
    db.commit()
    return None


@router.get("/compare", response_model=CropProfitComparisonResponse, summary="Compare estimated profitability across crops")
def compare_crops(
    land_area_acres: float = Query(default=1.0, gt=0, le=5000),
    db: Session = Depends(get_db),
):
    items = compare_crop_profitability(db, land_area_acres)
    return CropProfitComparisonResponse(
        land_area_acres=land_area_acres,
        items=items,
        disclaimer="Profit comparisons are estimates using average yields and sample market prices.",
    )
