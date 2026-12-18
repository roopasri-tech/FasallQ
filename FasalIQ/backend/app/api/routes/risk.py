"""Market risk and oversupply analysis endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.risk import RiskAnalysisItem, RiskOverviewResponse
from app.services.risk_service import analyze_all_crop_risks

router = APIRouter(prefix="/risk", tags=["Market Risk Analysis"])


@router.get("/analysis", response_model=RiskOverviewResponse, summary="Analyze market risk across all crops")
def get_risk_overview(db: Session = Depends(get_db)):
    return analyze_all_crop_risks(db)


@router.get("/analysis/{crop_id}", response_model=RiskAnalysisItem, summary="Get risk analysis for a specific crop")
def get_crop_risk(crop_id: int, db: Session = Depends(get_db)):
    overview = analyze_all_crop_risks(db)
    for item in overview["items"]:
        if item["crop_id"] == crop_id:
            return item
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop risk data not found.")
