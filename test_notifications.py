
from backend.database import SessionLocal
from backend.models import Event, Notification

db = SessionLocal()

try:
    event = db.query(Event).filter_by(
        event_type="DEMO_VEHICLE_EVENT"
    ).first()

    if event is None:
        raise Exception("Demo event not found")

    notification = db.query(Notification).filter_by(
        notification_code="DEMO-ALERT-001"
    ).first()

    if notification is None:
        notification = Notification(
            notification_code="DEMO-ALERT-001",
            event_id=event.id,
            title="Potential Traffic Incident",
            message="A synthetic traffic event requires human review.",
            notification_type="traffic_alert",
            status="unread"
        )

        db.add(notification)
        db.commit()

    print("Notification test passed!")
    print("Code:", notification.notification_code)
    print("Event ID:", notification.event_id)
    print("Status:", notification.status)

finally:
    db.close()
