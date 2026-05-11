import pytest

from app.models import NotificationStatus


@pytest.mark.unit
def test_send_notification_marks_sent(mocker):
    mock_repo = mocker.patch("app.services.notification.NotificationRepository")
    from app.models import Notification

    notif = Notification(
        id="abc",
        type="email",
        recipient="u@example.com",
        message="hi",
        status=NotificationStatus.QUEUED,
    )
    instance = mock_repo.return_value
    instance.get.return_value = notif
    instance.update_status.return_value = Notification(
        id="abc",
        type="email",
        recipient="u@example.com",
        message="hi",
        status=NotificationStatus.SENT,
    )

    from app.services.notification import NotificationService

    result = NotificationService(repo=instance).send("abc")
    assert result["status"] == NotificationStatus.SENT


@pytest.mark.unit
def test_send_notification_records_failure(mocker):
    mock_repo = mocker.patch("app.services.notification.NotificationRepository")
    from app.models import Notification

    notif = Notification(
        id="abc",
        type="email",
        recipient="u@example.com",
        message="hi",
        status=NotificationStatus.QUEUED,
    )
    instance = mock_repo.return_value
    instance.get.return_value = notif
    instance.update_status.return_value = Notification(
        id="abc",
        type="email",
        recipient="u@example.com",
        message="hi",
        status=NotificationStatus.FAILED,
        error_text="provider down",
    )
    mocker.patch(
        "app.providers.email.EmailProvider.send", side_effect=RuntimeError("provider down")
    )

    from app.services.notification import NotificationService

    result = NotificationService(repo=instance).send("abc")
    assert result["status"] == NotificationStatus.FAILED
    assert "provider down" in result["error"]


@pytest.mark.unit
def test_send_notification_handles_missing_id(mocker):
    mock_repo = mocker.patch("app.services.notification.NotificationRepository")
    instance = mock_repo.return_value
    instance.get.return_value = None

    from app.services.notification import NotificationService

    result = NotificationService(repo=instance).send("00000000-0000-0000-0000-000000000000")
    assert result["status"] == "not_found"
