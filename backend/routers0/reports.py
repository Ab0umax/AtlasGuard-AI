
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import Report

router = APIRouter(prefix="/api", tags=["Reports"])

@router.get("/reports")
def get_reports(db: Session = Depends(get_db)):
    reports = db.query(Report).all()
    return [
        {
            "id": r.id,
            "report_code": r.report_code,
            "event_id": r.event_id,
            "title": r.title,
            "details": r.details,
            "status": r.status,
            "reviewed_at": r.reviewed_at,
            "review_notes": r.review_notes,
            "created_at": r.created_at
        }
        for r in reports
    ]
