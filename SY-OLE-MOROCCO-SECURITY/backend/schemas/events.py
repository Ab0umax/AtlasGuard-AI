from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class EventCreate(BaseModel):
    event_type: str
    description: Optional[str] = None
    camera_id: int
    vehicle_id: Optional[int] = None
    review_status: str = "pending"
    evidence_path: Optional[str] = None
    event_timestamp: Optional[datetime] = None
    source_type: str = "simulation"


class EventResponse(EventCreate):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)