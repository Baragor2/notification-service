from app.models import Notification
from app.providers.base import BaseProvider


class SMSProvider(BaseProvider):
    def send(self, notification: Notification) -> None:
        pass
