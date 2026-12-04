
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import DemoWatchlist

router = APIRouter(prefix="/api", tags=["Demo Watchlist"])

@router.get("/watchlist")
def get_watchlist(db: Session = Depends(get_db)):
    items = db.query(DemoWatchlist).all()
    return [
        {
            "id": item.id,
            "demo_plate": item.demo_plate,
            "reason": item.reason,
            "is_active": item.is_active,
            "created_at": item.created_at
        }
        for item in items
    ]
