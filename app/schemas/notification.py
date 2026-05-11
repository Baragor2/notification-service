from typing import Any, Literal

from pydantic import BaseModel, Field

NotificationStatusLiteral = Literal["pending", "queued", "sent", "failed"]
NotificationTypeLiteral = Literal["email", "sms", "telegram"]


class CreateNotificationRequest(BaseModel):
    type: NotificationTypeLiteral = Field(description="Delivery channel")
    recipient: str = Field(description="Email address, E.164 phone, or Telegram @username/chat_id")
    message: str = Field(description="Notification body")
    subject: str | None = Field(default=None, description="Subject line (email only)")
    channel_data: Any = Field(default=None, description="Extra provider-specific payload (JSON)")


class NotificationResponse(BaseModel):
    id: str = Field(description="UUID of the notification")
    type: NotificationTypeLiteral
    recipient: str
    message: str
    status: NotificationStatusLiteral
    subject: str | None
    error: str | None = Field(description="Error message when status=failed")
    channel_data: Any
    created_at: str | None
    updated_at: str | None


class CreateNotificationResponse(BaseModel):
    id: str = Field(description="UUID of the created notification")
    status: NotificationStatusLiteral


class ListNotificationsResponse(BaseModel):
    items: list[NotificationResponse]
    limit: int
    offset: int
    total: int


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None


class ValidationErrorResponse(BaseModel):
    error: str = "validation_error"
    details: dict[str, str]
