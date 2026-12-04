
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Camera


router = APIRouter(
    prefix="/api",
    tags=["Cameras"]
)


@router.get("/cameras")
def get_cameras(db: Session = Depends(get_db)):
    cameras = db.query(Camera).all()

    return [
        {
            "id": camera.id,
            "camera_code": camera.camera_code,
            "name": camera.name,
            "location": camera.location,
            "status": camera.status,
            "source_type": camera.source_type,
            "video_source": camera.video_source,
            "created_at": camera.created_at
        }
        for camera in cameras
    ]


