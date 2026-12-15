
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Event

router = APIRouter(prefix="/api", tags=["Events"])

@router.get("/events")
def get_events(db: Session = Depends(get_db)):
    events = db.query(Event).all()
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "description": e.description,
            "camera_id": e.camera_id,
            "vehicle_id": e.vehicle_id,
            "review_status": e.review_status,
            "evidence_path": e.evidence_path,
            "event_timestamp": e.event_timestamp,
            "source_type": e.source_type,
            "created_at": e.created_at
        }
        for e in events
    ]
