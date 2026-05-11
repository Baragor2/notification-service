from abc import ABC, abstractmethod

from app.models import Notification


class BaseProvider(ABC):
    @abstractmethod
    def send(self, notification: Notification) -> None: ...
