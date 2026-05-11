import pytest

from app.schemas.notification import CreateNotificationResponse, NotificationResponse


@pytest.mark.unit
def test_create_notification_returns_201(mocker):
    mocker.patch(
        "app.services.notification.NotificationService.create",
        return_value=CreateNotificationResponse(id="test-id", status="queued"),
    )
    from app import create_app
    from app.config import TEST_FLASK_CONFIG

    client = create_app(TEST_FLASK_CONFIG).test_client()
    resp = client.post(
        "/api/v1/notifications",
        json={"type": "email", "recipient": "user@example.com", "message": "hello"},
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["id"] == "test-id"
    assert data["status"] == "queued"


@pytest.mark.unit
def test_create_notification_invalid_email(mocker):
    from app import create_app
    from app.config import TEST_FLASK_CONFIG

    client = create_app(TEST_FLASK_CONFIG).test_client()
    resp = client.post(
        "/api/v1/notifications",
        json={"type": "email", "recipient": "not-an-email", "message": "x"},
    )
    assert resp.status_code == 400
    body = resp.get_json()
    assert body["error"] == "validation_error"
    assert "recipient" in body["details"]


@pytest.mark.unit
def test_get_notification(mocker):
    mocker.patch(
        "app.services.notification.NotificationService.get",
        return_value=NotificationResponse(
            id="test-id",
            type="email",
            recipient="u@example.com",
            message="hi",
            status="sent",
            subject=None,
            error=None,
            channel_data=None,
            created_at=None,
            updated_at=None,
        ),
    )
    from app import create_app
    from app.config import TEST_FLASK_CONFIG

    client = create_app(TEST_FLASK_CONFIG).test_client()
    resp = client.get("/api/v1/notifications/test-id")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "sent"


@pytest.mark.unit
def test_get_notification_not_found(mocker):
    from app.exceptions import NotFoundException

    mocker.patch(
        "app.services.notification.NotificationService.get",
        side_effect=NotFoundException("not found"),
    )
    from app import create_app
    from app.config import TEST_FLASK_CONFIG

    client = create_app(TEST_FLASK_CONFIG).test_client()
    resp = client.get("/api/v1/notifications/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.unit
def test_list_notifications(mocker):
    from app.schemas.notification import ListNotificationsResponse

    mocker.patch(
        "app.services.notification.NotificationService.list",
        return_value=ListNotificationsResponse(items=[], limit=10, offset=0, total=0),
    )
    from app import create_app
    from app.config import TEST_FLASK_CONFIG

    client = create_app(TEST_FLASK_CONFIG).test_client()
    resp = client.get("/api/v1/notifications?limit=10&offset=0")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["total"] == 0
    assert body["items"] == []
