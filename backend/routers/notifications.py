
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Notification

router = APIRouter(prefix="/api", tags=["Notifications"])

@router.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    items = db.query(Notification).all()
    return [
        {
            "id": n.id,
            "notification_code": n.notification_code,
            "event_id": n.event_id,
            "title": n.title,
            "message": n.message,
            "notification_type": n.notification_type,
            "status": n.status,
            "created_at": n.created_at
        }
        for n in items
    ]
