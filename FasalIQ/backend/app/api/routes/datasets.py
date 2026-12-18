"""Dataset CSV upload and import history routes (Admin only)."""

from typing import List
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.core.config import settings
from app.database.session import get_db
from app.models import Dataset, User
from app.schemas.dataset import DatasetResponse, DatasetUploadResult
from app.services.audit_service import log_action
from app.services.dataset_service import import_csv_dataset

router = APIRouter(prefix="/datasets", tags=["Datasets & CSV Import"])


@router.get("", response_model=List[DatasetResponse], summary="List uploaded datasets (Admin only)")
def list_datasets(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(Dataset).order_by(Dataset.created_at.desc()).all()


@router.post(
    "/upload",
    response_model=DatasetUploadResult,
    status_code=status.HTTP_201_CREATED,
    summary="Upload CSV market prices or arrivals dataset (Admin only)",
)
async def upload_dataset(
    file: UploadFile = File(...),
    dataset_type: str = Form(..., pattern="^(market_prices|market_arrivals)$"),
    source_label: str = Form(default="ADMIN_UPLOAD_CSV"),
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    filename = file.filename or ""
    if not filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only UTF-8 .csv files are permitted.",
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    try:
        dataset_rec, errors = import_csv_dataset(
            db=db,
            content_bytes=content,
            filename=filename,
            dataset_type=dataset_type,
            source_label=source_label.strip()[:60] or "ADMIN_UPLOAD_CSV",
            uploaded_by=admin.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    log_action(
        db,
        action="UPLOAD_DATASET",
        resource_type="dataset",
        user_id=admin.id,
        resource_id=str(dataset_rec.id),
        details=f"Uploaded {dataset_rec.filename} ({dataset_type}): imported={dataset_rec.imported_count}, skipped={dataset_rec.skipped_count}",
    )
    db.commit()

    return DatasetUploadResult(
        dataset=DatasetResponse.model_validate(dataset_rec),
        message=f"Processed {dataset_rec.row_count} rows: {dataset_rec.imported_count} imported, {dataset_rec.skipped_count} skipped.",
        errors_preview=errors,
    )
