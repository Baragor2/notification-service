from app.models import Notification
from app.schemas.notification import NotificationResponse


def notification_to_response(notif: Notification) -> NotificationResponse:
    return NotificationResponse(
        id=notif.id,
        type=notif.type,
        recipient=notif.recipient,
        message=notif.message,
        status=notif.status,
        subject=notif.subject,
        error=notif.error_text,
        channel_data=notif.channel_data,
        created_at=notif.created_at.isoformat() if notif.created_at else None,
        updated_at=notif.updated_at.isoformat() if notif.updated_at else None,
    )
