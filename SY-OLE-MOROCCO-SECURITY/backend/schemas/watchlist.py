from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class WatchlistCreate(BaseModel):
    demo_plate: str
    reason: str
    is_active: int = 1


class WatchlistResponse(WatchlistCreate):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)