
from backend.database import engine, Base, SessionLocal
from backend.models import Camera

Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    cameras = [
        Camera(
            camera_code="CAM-001",
            name="Camera Alpha",
            location="Demo Zone A",
            status="online",
            source_type="virtual"
        ),
        Camera(
            camera_code="CAM-002",
            name="Camera Bravo",
            location="Demo Zone B",
            status="online",
            source_type="virtual"
        ),
        Camera(
            camera_code="CAM-003",
            name="Camera Charlie",
            location="Demo Zone C",
            status="offline",
            source_type="virtual"
        )
    ]

    for camera in cameras:
        existing = db.query(Camera).filter_by(
            camera_code=camera.camera_code
        ).first()

        if not existing:
            db.add(camera)

    db.commit()

    print("Virtual cameras registered successfully!")

    for camera in db.query(Camera).all():
        print(camera.camera_code, camera.name, camera.status)

finally:
    db.close()
