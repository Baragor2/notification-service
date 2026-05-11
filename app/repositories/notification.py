from app.extensions import db
from app.models import Notification, NotificationStatus
from app.repositories.base import SqlAlchemyCrudRepository


class NotificationRepository(SqlAlchemyCrudRepository[Notification]):
    model = Notification

    def create(
        self,
        type: str,
        recipient: str,
        message: str,
        subject: str | None,
        channel_data: str | None,
    ) -> Notification:
        return self.save(
            Notification(
                type=type,
                recipient=recipient,
                message=message,
                subject=subject,
                channel_data=channel_data,
                status=NotificationStatus.QUEUED,
            )
        )

    def update_status(
        self,
        notification_id: str,
        status: str,
        error_text: str | None = None,
    ) -> Notification | None:
        notif = self.get(notification_id)
        if notif is None:
            return None
        notif.status = status
        notif.error_text = error_text
        return self.save(notif)

    def list(
        self,
        status: str | None,
        limit: int,
        offset: int,
    ) -> tuple[list[Notification], int]:
        query = db.select(Notification)
        if status:
            query = query.where(Notification.status == status)
        total = db.session.scalar(db.select(db.func.count()).select_from(query.subquery()))
        rows = db.session.scalars(
            query.order_by(Notification.created_at.desc()).limit(limit).offset(offset)
        ).all()
        return list(rows), total
