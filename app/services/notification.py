import json

from app.exceptions import NotFoundException
from app.models import NotificationStatus, NotificationType
from app.providers.base import BaseProvider
from app.providers.email import EmailProvider
from app.providers.sms import SMSProvider
from app.providers.telegram import TelegramProvider
from app.repositories.notification import NotificationRepository
from app.schemas.notification import (
    CreateNotificationResponse,
    ListNotificationsResponse,
    NotificationResponse,
)
from app.services.converters.notification import notification_to_response
from app.utils.logging import get_logger
from app.utils.validators import validate_create_payload

log = get_logger("services.notification")

_PROVIDERS: dict[str, BaseProvider] = {
    NotificationType.EMAIL: EmailProvider(),
    NotificationType.SMS: SMSProvider(),
    NotificationType.TELEGRAM: TelegramProvider(),
}


class NotificationService:
    def __init__(self, repo: NotificationRepository | None = None) -> None:
        self._repo = repo or NotificationRepository()

    def create(self, payload: dict) -> CreateNotificationResponse:
        data = validate_create_payload(payload)
        channel_data = (
            json.dumps(data["channel_data"], ensure_ascii=False)
            if data["channel_data"] is not None
            else None
        )
        notif = self._repo.create(
            type=data["type"],
            recipient=data["recipient"],
            message=data["message"],
            subject=data["subject"],
            channel_data=channel_data,
        )
        log.info(
            "notification queued",
            extra={"event": "service.create", "notification_id": notif.id, "type": notif.type},
        )
        from app.tasks import send_notification

        send_notification.delay(notif.id)
        return CreateNotificationResponse(id=notif.id, status=notif.status)

    def get(self, notification_id: str) -> NotificationResponse:
        notif = self._repo.get(notification_id)
        if notif is None:
            raise NotFoundException(f"Notification {notification_id} not found")
        return notification_to_response(notif)

    def list(
        self,
        status: str | None,
        limit: int,
        offset: int,
    ) -> ListNotificationsResponse:
        rows, total = self._repo.list(status=status, limit=limit, offset=offset)
        return ListNotificationsResponse(
            items=[notification_to_response(n) for n in rows],
            limit=limit,
            offset=offset,
            total=total,
        )

    def send(self, notification_id: str) -> dict:
        notif = self._repo.get(notification_id)
        if notif is None:
            log.error(
                "notification not found",
                extra={"event": "service.send.notfound", "notification_id": notification_id},
            )
            return {"id": notification_id, "status": "not_found"}

        provider = _PROVIDERS[notif.type]
        log.info(
            "sending notification",
            extra={
                "event": "service.send.start",
                "notification_id": notif.id,
                "type": notif.type,
                "recipient": notif.recipient,
            },
        )
        try:
            provider.send(notif)
        except Exception as exc:
            updated = self._repo.update_status(notif.id, NotificationStatus.FAILED, str(exc))
            log.error(
                "send failed",
                extra={
                    "event": "service.send.failed",
                    "notification_id": notif.id,
                    "error": str(exc),
                },
            )
            return {"id": notif.id, "status": updated.status, "error": updated.error_text}

        updated = self._repo.update_status(notif.id, NotificationStatus.SENT)
        log.info("send succeeded", extra={"event": "service.send.ok", "notification_id": notif.id})
        return {"id": notif.id, "status": updated.status}
