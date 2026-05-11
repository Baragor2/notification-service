import pytest


@pytest.mark.integration
def test_create_and_get_notification(integration_client):
    resp = integration_client.post(
        "/api/v1/notifications",
        json={"type": "email", "recipient": "user@example.com", "message": "hello"},
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert "id" in data
    assert data["status"] in ("queued", "sent")

    notif_id = data["id"]
    resp = integration_client.get(f"/api/v1/notifications/{notif_id}")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["id"] == notif_id
    assert body["status"] in ("queued", "sent", "failed")


@pytest.mark.integration
def test_list_with_pagination(integration_client):
    for i in range(3):
        integration_client.post(
            "/api/v1/notifications",
            json={"type": "sms", "recipient": "+14155552671", "message": f"msg {i}"},
        )

    resp = integration_client.get("/api/v1/notifications?limit=2&offset=0")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["limit"] == 2
    assert body["offset"] == 0
    assert body["total"] >= 3
    assert len(body["items"]) == 2


@pytest.mark.integration
def test_list_filter_by_status(integration_client):
    resp = integration_client.get("/api/v1/notifications?status=sent")
    assert resp.status_code == 200
    body = resp.get_json()
    assert all(item["status"] == "sent" for item in body["items"])


@pytest.mark.integration
def test_get_unknown_returns_404(integration_client):
    resp = integration_client.get("/api/v1/notifications/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


@pytest.mark.integration
def test_invalid_payload_returns_400(integration_client):
    resp = integration_client.post(
        "/api/v1/notifications",
        json={"type": "email", "recipient": "bad", "message": "x"},
    )
    assert resp.status_code == 400
    assert resp.get_json()["error"] == "validation_error"
