
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Vehicle


router = APIRouter(
    prefix="/api",
    tags=["Vehicles"]
)


@router.get("/vehicles")
def get_vehicles(db: Session = Depends(get_db)):
    vehicles = db.query(Vehicle).all()

    return [
        {
            "id": vehicle.id,
            "vehicle_code": vehicle.vehicle_code,
            "vehicle_type": vehicle.vehicle_type,
            "color": vehicle.color,
            "zone": vehicle.zone,
            "demo_plate": vehicle.demo_plate,
            "status": vehicle.status,
            "created_at": vehicle.created_at
        }
        for vehicle in vehicles
    ]
