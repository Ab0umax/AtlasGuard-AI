"""Create and safely extend the CITYGUARD-AI SQLite schema."""
from sqlalchemy import inspect, text

from backend.database import Base, engine
from backend import models  # noqa: F401 - registers ORM models with Base

# Additive compatibility migrations for databases created by earlier project
# versions. Existing rows are preserved; new columns get safe demo defaults.
_ADDITIVE_COLUMNS = {
    "cameras": {
        "camera_code": "VARCHAR(50)",
        "name": "VARCHAR(100) DEFAULT 'Camera'",
        "location": "VARCHAR(150) DEFAULT 'Unknown'",
        "status": "VARCHAR(20) DEFAULT 'offline'",
        "source_type": "VARCHAR(30) DEFAULT 'virtual'",
        "video_source": "VARCHAR(255)",
        "created_at": "DATETIME",
    },
    "vehicles": {
        "vehicle_code": "VARCHAR(50)",
        "vehicle_type": "VARCHAR(50) DEFAULT 'unknown'",
        "color": "VARCHAR(30)",
        "zone": "VARCHAR(100) DEFAULT 'Unknown'",
        "demo_plate": "VARCHAR(30)",
        "status": "VARCHAR(30) DEFAULT 'active'",
        "created_at": "DATETIME",
    },
    "events": {
        "event_type": "VARCHAR(100) DEFAULT 'general'",
        "description": "TEXT",
        "camera_id": "INTEGER",
        "vehicle_id": "INTEGER",
        "review_status": "VARCHAR(30) DEFAULT 'pending'",
        "evidence_path": "VARCHAR(255)",
        "event_timestamp": "DATETIME",
        "source_type": "VARCHAR(30) DEFAULT 'simulation'",
        "created_at": "DATETIME",
    },
    "reports": {
        "report_code": "VARCHAR(50)",
        "event_id": "INTEGER",
        "title": "VARCHAR(150) DEFAULT 'Event report'",
        "details": "TEXT",
        "status": "VARCHAR(30) DEFAULT 'pending_review'",
        "reviewed_at": "DATETIME",
        "review_notes": "TEXT",
        "created_at": "DATETIME",
    },
    "demo_watchlist": {
        "demo_plate": "VARCHAR(30)",
        "reason": "VARCHAR(150) DEFAULT 'Demo entry'",
        "is_active": "INTEGER DEFAULT 1",
        "created_at": "DATETIME",
    },
    "notifications": {
        "notification_code": "VARCHAR(50)",
        "event_id": "INTEGER",
        "title": "VARCHAR(150) DEFAULT 'Notification'",
        "message": "TEXT DEFAULT ''",
        "notification_type": "VARCHAR(50) DEFAULT 'traffic_alert'",
        "status": "VARCHAR(30) DEFAULT 'unread'",
        "created_at": "DATETIME",
    },
}


def init_db() -> None:
    # Creates missing tables first. Existing tables are not overwritten.
    Base.metadata.create_all(bind=engine)

    inspector = inspect(engine)
    with engine.begin() as connection:
        for table_name, expected_columns in _ADDITIVE_COLUMNS.items():
            if not inspector.has_table(table_name):
                continue
            existing = {column["name"] for column in inspect(engine).get_columns(table_name)}
            for column_name, column_definition in expected_columns.items():
                if column_name not in existing:
                    connection.execute(
                        text(
                            f'ALTER TABLE "{table_name}" '
                            f'ADD COLUMN "{column_name}" {column_definition}'
                        )
                    )

    # Re-inspect after additive migrations; this catches missing essential
    # columns without deleting or replacing user data.
    inspector = inspect(engine)
    required = {
        "cameras": {"id", "camera_code", "name", "location", "status"},
        "vehicles": {"id", "vehicle_code", "vehicle_type", "zone", "demo_plate"},
        "events": {"id", "event_type", "camera_id"},
        "reports": {"id", "report_code", "event_id", "title"},
        "demo_watchlist": {"id", "demo_plate", "reason"},
        "notifications": {"id", "notification_code", "event_id", "title", "message"},
    }
    for table_name, required_columns in required.items():
        actual = {column["name"] for column in inspector.get_columns(table_name)}
        missing = required_columns - actual
        if missing:
            raise RuntimeError(f"Database table {table_name} is missing columns: {sorted(missing)}")


if __name__ == "__main__":
    init_db()
    print("CITYGUARD-AI database initialized successfully.")
