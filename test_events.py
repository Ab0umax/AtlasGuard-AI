
from backend.database import SessionLocal
from backend.models import Camera, Event, Report

db = SessionLocal()

try:
    camera = db.query(Camera).filter_by(
        camera_code="CAM-001"
    ).first()

    if camera is None:
        raise Exception("Demo camera not found")

    event = Event(
        event_type="DEMO_VEHICLE_EVENT",
        description="Synthetic traffic event for testing",
        camera_id=camera.id,
        review_status="pending"
    )

    db.add(event)
    db.flush()

    report = Report(
        report_code="DEMO-REPORT-001",
        event_id=event.id,
        title="Demo Traffic Event",
        details="Synthetic event generated for database testing",
        status="pending_review"
    )

    db.add(report)
    db.commit()

    print("Event and report created successfully!")
    print("Event ID:", event.id)
    print("Report:", report.report_code)
    print("Camera:", camera.camera_code)

except Exception as error:
    db.rollback()
    print("Test failed:", error)

finally:
    db.close()
