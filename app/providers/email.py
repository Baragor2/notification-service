from app.models import Notification
from app.providers.base import BaseProvider


class EmailProvider(BaseProvider):
    def send(self, notification: Notification) -> None:
        pass
