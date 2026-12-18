"""Dataset upload and audit schemas."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class DatasetResponse(BaseModel):
    id: int
    filename: str
    dataset_type: str
    source_label: str
    row_count: int
    imported_count: int
    skipped_count: int
    status: str
    error_summary: Optional[str] = None
    uploaded_by: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DatasetUploadResult(BaseModel):
    dataset: DatasetResponse
    message: str
    errors_preview: List[str] = []
