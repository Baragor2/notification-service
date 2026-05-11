from app.extensions import celery
from app.utils.logging import get_logger

log = get_logger("worker")


@celery.task(name="app.tasks.send_notification", max_retries=0)
def send_notification(notification_id: str) -> dict:
    from app.services.notification import NotificationService

    return NotificationService().send(notification_id)
