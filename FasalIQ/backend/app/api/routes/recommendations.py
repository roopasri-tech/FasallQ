"""AI Crop Recommendation and history routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.ml.predictor import predictor
from app.models import CropRecommendation, User
from app.schemas.recommendation import (
    RecommendationRequest,
    RecommendationResponse,
    RecommendedCropItem,
)
from app.services.audit_service import log_action
from app.services.recommendation_service import generate_top_recommendations

router = APIRouter(prefix="/recommendations", tags=["AI Crop Recommendations"])


def _to_response(rec: CropRecommendation) -> RecommendationResponse:
    return RecommendationResponse(
        id=rec.id,
        location=rec.location,
        land_area_acres=rec.land_area_acres,
        soil_type=rec.soil_type,
        soil_ph=rec.soil_ph,
        water_availability=rec.water_availability,
        budget_inr=rec.budget_inr,
        season=rec.season,
        crop_preferences=rec.crop_preferences,
        top_crop_name=rec.top_crop_name,
        model_version=rec.model_version,
        recommendations=[RecommendedCropItem(**item) for item in rec.recommendations_json],
        data_disclaimer=rec.data_disclaimer,
        created_at=rec.created_at,
    )


@router.get("/model-info", summary="Get ML model version and training metadata")
def model_info():
    return {
        "model_version": predictor.model_version,
        "metadata": predictor.metadata,
    }


@router.post(
    "",
    response_model=RecommendationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate top 5 AI crop recommendations",
)
def create_recommendation(
    payload: RecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = generate_top_recommendations(db, current_user.id, payload)
    log_action(
        db,
        action="GENERATE_RECOMMENDATION",
        resource_type="crop_recommendation",
        user_id=current_user.id,
        resource_id=str(rec.id),
        details=f"Top crop: {rec.top_crop_name} ({rec.season}, {rec.soil_type})",
    )
    db.commit()
    return _to_response(rec)


@router.get(
    "/history",
    response_model=List[RecommendationResponse],
    summary="Get logged-in farmer's recommendation history",
)
def list_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(CropRecommendation)
        .filter(CropRecommendation.user_id == current_user.id)
        .order_by(CropRecommendation.created_at.desc())
        .all()
    )
    return [_to_response(r) for r in rows]


@router.get(
    "/{rec_id}",
    response_model=RecommendationResponse,
    summary="Get single recommendation details",
)
def get_recommendation(
    rec_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = db.query(CropRecommendation).filter(CropRecommendation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recommendation not found.")
    if rec.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this record.")
    return _to_response(rec)


@router.delete(
    "/{rec_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a saved recommendation",
)
def delete_recommendation(
    rec_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rec = db.query(CropRecommendation).filter(CropRecommendation.id == rec_id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recommendation not found.")
    if rec.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized.")
    db.delete(rec)
    db.commit()
    return None
