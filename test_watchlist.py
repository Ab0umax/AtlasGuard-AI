
from backend.database import SessionLocal
from backend.models import DemoWatchlist

db = SessionLocal()

try:
    demo_entry = db.query(DemoWatchlist).filter_by(
        demo_plate="DEMO-4821"
    ).first()

    if demo_entry is None:
        demo_entry = DemoWatchlist(
            demo_plate="DEMO-4821",
            reason="Synthetic stolen-vehicle alert scenario",
            is_active=1
        )
        db.add(demo_entry)
        db.commit()

    print("Demo watchlist test passed!")

    for item in db.query(DemoWatchlist).all():
        print(
            "Plate:", item.demo_plate,
            "| Active:", item.is_active,
            "| Reason:", item.reason
        )

finally:
    db.close()
