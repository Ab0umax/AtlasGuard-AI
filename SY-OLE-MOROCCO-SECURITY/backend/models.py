
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func

from backend.database import Base


class Camera(Base):
    __tablename__ = "cameras"

    id = Column(Integer, primary_key=True, index=True)
    camera_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    location = Column(String(150), nullable=False)
    status = Column(String(20), default="offline")
    source_type = Column(String(30), default="virtual")
    video_source = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_code = Column(String(50), unique=True, nullable=False)
    vehicle_type = Column(String(50), nullable=False)
    color = Column(String(30), nullable=True)
    zone = Column(String(100), nullable=False)

    # Synthetic demo plate only
    demo_plate = Column(String(30), unique=True, nullable=False)

    status = Column(String(30), default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    camera_id = Column(Integer, ForeignKey("cameras.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    review_status = Column(String(30), default="pending")
    evidence_path = Column(String(255), nullable=True)
    event_timestamp = Column(DateTime(timezone=True), nullable=True)
    source_type = Column(String(30), default="simulation")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    report_code = Column(String(50), unique=True, nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    title = Column(String(150), nullable=False)
    details = Column(Text, nullable=True)
    status = Column(String(30), default="pending_review")
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    review_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DemoWatchlist(Base):
    __tablename__ = "demo_watchlist"

    id = Column(Integer, primary_key=True, index=True)
    demo_plate = Column(String(30), unique=True, nullable=False)
    reason = Column(String(150), nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())





class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    notification_code = Column(
        String(50), unique=True, nullable=False
    )

    event_id = Column(
        Integer,
        ForeignKey("events.id"),
        nullable=False
    )

    title = Column(String(150), nullable=False)
    message = Column(Text, nullable=False)

    notification_type = Column(
        String(50), default="traffic_alert"
    )

    status = Column(String(30), default="unread")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
