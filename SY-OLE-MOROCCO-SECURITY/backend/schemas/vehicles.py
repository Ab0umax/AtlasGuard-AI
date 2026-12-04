from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class VehicleCreate(BaseModel):
    vehicle_code: str
    vehicle_type: str
    color: Optional[str] = None
    zone: str
    demo_plate: str
    status: str = "active"


class VehicleResponse(VehicleCreate):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)