from flask_openapi3 import APIBlueprint, Tag
from pydantic import BaseModel, Field

from app.schemas.notification import (
    CreateNotificationRequest,
    CreateNotificationResponse,
    ErrorResponse,
    ListNotificationsResponse,
    NotificationResponse,
    NotificationStatusLiteral,
    ValidationErrorResponse,
)
from app.services.notification import NotificationService
from app.utils.validators import ValidationError

tag = Tag(name="Notifications", description="Manage and track notifications")
bp = APIBlueprint("notifications", __name__, url_prefix="/api/v1/notifications", abp_tags=[tag])
_service = NotificationService()

_errors = {400: ValidationErrorResponse, 404: ErrorResponse}


class _NotifPath(BaseModel):
    notif_id: str


class _ListQuery(BaseModel):
    status: NotificationStatusLiteral | None = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


@bp.post(
    "",
    responses={201: CreateNotificationResponse, **_errors},
    summary="Create notification",
)
def create_notification(body: CreateNotificationRequest):
    result = _service.create(body.model_dump())
    return result.model_dump(), 201


@bp.get(
    "/<notif_id>",
    responses={200: NotificationResponse, **_errors},
    summary="Get notification status",
)
def get_notification(path: _NotifPath):
    result = _service.get(path.notif_id)
    return {"id": result.id, "status": result.status, "error": result.error}, 200


@bp.get(
    "",
    responses={200: ListNotificationsResponse, **_errors},
    summary="List notifications",
)
def list_notifications(query: _ListQuery):
    try:
        result = _service.list(
            status=query.status,
            limit=query.limit,
            offset=query.offset,
        )
    except ValidationError as exc:
        raise exc
    return result.model_dump(), 200
