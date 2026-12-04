from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class CameraCreate(BaseModel):
    camera_code: str
    name: str
    location: str
    status: str = "offline"
    source_type: str = "virtual"
    video_source: Optional[str] = None


class CameraResponse(CameraCreate):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)