"""Crop catalog CRUD endpoints (public read, admin write)."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database.session import get_db
from app.models import Crop, User
from app.schemas.crop import CropCreate, CropResponse, CropUpdate
from app.services.audit_service import log_action

router = APIRouter(prefix="/crops", tags=["Crops"])


@router.get("", response_model=List[CropResponse], summary="List crops with optional filters")
def list_crops(
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    season: Optional[str] = Query(default=None),
    include_inactive: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(Crop)
    if not include_inactive:
        query = query.filter(Crop.is_active.is_(True))
    if search:
        query = query.filter(Crop.name.ilike(f"%{search.strip()}%"))
    if category:
        query = query.filter(Crop.category.ilike(category.strip()))
    if season:
        query = query.filter(Crop.seasons.ilike(f"%{season.strip()}%"))
    return query.order_by(Crop.name.asc()).all()


@router.get("/{crop_id}", response_model=CropResponse, summary="Get crop details by ID")
def get_crop(crop_id: int, db: Session = Depends(get_db)):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found.")
    return crop


@router.post(
    "",
    response_model=CropResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new crop (Admin only)",
)
def create_crop(
    payload: CropCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    existing = db.query(Crop).filter(Crop.name.ilike(payload.name.strip())).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A crop with this name already exists.",
        )
    if payload.ideal_ph_min > payload.ideal_ph_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ideal_ph_min cannot exceed ideal_ph_max.",
        )

    crop = Crop(**payload.model_dump())
    crop.name = crop.name.strip()
    db.add(crop)
    db.flush()
    log_action(
        db,
        action="CREATE_CROP",
        resource_type="crop",
        user_id=admin.id,
        resource_id=str(crop.id),
        details=f"Added crop {crop.name}",
    )
    db.commit()
    db.refresh(crop)
    return crop


@router.put("/{crop_id}", response_model=CropResponse, summary="Update crop (Admin only)")
def update_crop(
    crop_id: int,
    payload: CropUpdate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(crop, field, value)

    if crop.ideal_ph_min > crop.ideal_ph_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ideal_ph_min cannot exceed ideal_ph_max.",
        )

    log_action(
        db,
        action="UPDATE_CROP",
        resource_type="crop",
        user_id=admin.id,
        resource_id=str(crop.id),
        details=f"Updated crop {crop.name}",
    )
    db.commit()
    db.refresh(crop)
    return crop


@router.delete("/{crop_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete crop (Admin only)")
def delete_crop(
    crop_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found.")
    crop_name = crop.name
    db.delete(crop)
    log_action(
        db,
        action="DELETE_CROP",
        resource_type="crop",
        user_id=admin.id,
        resource_id=str(crop_id),
        details=f"Deleted crop {crop_name}",
    )
    db.commit()
    return None
