"""Farmer profile and farm details management routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import (
    CropRecommendation,
    FarmDetail,
    FarmerProfile,
    ProfitCalculation,
    User,
)
from app.schemas.farmer import (
    FarmDetailCreate,
    FarmDetailResponse,
    FarmDetailUpdate,
    FarmerProfileResponse,
    FarmerProfileUpdate,
)
from app.services.audit_service import log_action

router = APIRouter(prefix="/farmers", tags=["Farmer Profile & Farms"])


@router.get("/profile", response_model=FarmerProfileResponse, summary="Get farmer profile")
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    if not profile:
        profile = FarmerProfile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)

    return FarmerProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=current_user.full_name,
        email=current_user.email,
        phone=profile.phone,
        village=profile.village,
        district=profile.district,
        state=profile.state,
        preferred_language=profile.preferred_language,
        experience_years=profile.experience_years,
        farming_type=profile.farming_type,
        bio=profile.bio,
        updated_at=profile.updated_at,
    )


@router.put("/profile", response_model=FarmerProfileResponse, summary="Update farmer profile")
def update_profile(
    payload: FarmerProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == current_user.id).first()
    if not profile:
        profile = FarmerProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    update_data = payload.model_dump(exclude_unset=True)
    if "full_name" in update_data and update_data["full_name"]:
        current_user.full_name = update_data.pop("full_name").strip()
    else:
        update_data.pop("full_name", None)

    for field, value in update_data.items():
        setattr(profile, field, value)

    log_action(
        db,
        action="UPDATE_PROFILE",
        resource_type="farmer_profile",
        user_id=current_user.id,
        resource_id=str(profile.id),
    )
    db.commit()
    db.refresh(profile)
    db.refresh(current_user)

    return FarmerProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=current_user.full_name,
        email=current_user.email,
        phone=profile.phone,
        village=profile.village,
        district=profile.district,
        state=profile.state,
        preferred_language=profile.preferred_language,
        experience_years=profile.experience_years,
        farming_type=profile.farming_type,
        bio=profile.bio,
        updated_at=profile.updated_at,
    )


@router.get("/dashboard-stats", summary="Farmer personal dashboard KPI summary")
def get_farmer_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    farms = db.query(FarmDetail).filter(FarmDetail.user_id == current_user.id).all()
    total_acres = round(sum(f.land_area_acres for f in farms), 2)
    rec_count = (
        db.query(CropRecommendation)
        .filter(CropRecommendation.user_id == current_user.id)
        .count()
    )
    latest_rec = (
        db.query(CropRecommendation)
        .filter(CropRecommendation.user_id == current_user.id)
        .order_by(CropRecommendation.created_at.desc())
        .first()
    )
    calc_count = (
        db.query(ProfitCalculation)
        .filter(ProfitCalculation.user_id == current_user.id)
        .count()
    )
    latest_calc = (
        db.query(ProfitCalculation)
        .filter(ProfitCalculation.user_id == current_user.id)
        .order_by(ProfitCalculation.created_at.desc())
        .first()
    )

    return {
        "total_farms": len(farms),
        "total_land_acres": total_acres,
        "total_recommendations": rec_count,
        "total_profit_calculations": calc_count,
        "latest_recommended_crop": latest_rec.top_crop_name if latest_rec else None,
        "latest_estimated_profit_inr": latest_calc.expected_profit_inr if latest_calc else None,
    }


@router.get("/farms", response_model=List[FarmDetailResponse], summary="List farmer's farms")
def list_farms(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(FarmDetail)
        .filter(FarmDetail.user_id == current_user.id)
        .order_by(FarmDetail.created_at.desc())
        .all()
    )


@router.post(
    "/farms",
    response_model=FarmDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new farm plot",
)
def create_farm(
    payload: FarmDetailCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    farm = FarmDetail(user_id=current_user.id, **payload.model_dump())
    db.add(farm)
    db.flush()
    log_action(
        db,
        action="CREATE_FARM",
        resource_type="farm_detail",
        user_id=current_user.id,
        resource_id=str(farm.id),
        details=f"Added farm '{farm.farm_name}' ({farm.land_area_acres} acres)",
    )
    db.commit()
    db.refresh(farm)
    return farm


@router.put("/farms/{farm_id}", response_model=FarmDetailResponse, summary="Update a farm plot")
def update_farm(
    farm_id: int,
    payload: FarmDetailUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    farm = (
        db.query(FarmDetail)
        .filter(FarmDetail.id == farm_id, FarmDetail.user_id == current_user.id)
        .first()
    )
    if not farm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(farm, field, value)

    db.commit()
    db.refresh(farm)
    return farm


@router.delete("/farms/{farm_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a farm plot")
def delete_farm(
    farm_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    farm = (
        db.query(FarmDetail)
        .filter(FarmDetail.id == farm_id, FarmDetail.user_id == current_user.id)
        .first()
    )
    if not farm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farm not found.")

    db.delete(farm)
    db.commit()
    return None
