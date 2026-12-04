from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class NotificationCreate(BaseModel):
    notification_code: str
    event_id: int
    title: str
    message: str
    notification_type: str = "traffic_alert"
    status: str = "unread"


class NotificationResponse(NotificationCreate):
    id: int
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)