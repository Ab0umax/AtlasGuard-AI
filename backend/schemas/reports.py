from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class ReportCreate(BaseModel):
    report_code: str
    event_id: int
    title: str
    details: Optional[str] = None
    status: str = "pending_review"


class ReportResponse(ReportCreate):
    id: int
    reviewed_at: Optional[datetime] = None
    review_notes: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)