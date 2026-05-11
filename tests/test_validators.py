import pytest

from app.utils.validators import ValidationError, validate_create_payload


@pytest.mark.unit
def test_missing_required_fields_raises():
    with pytest.raises(ValidationError) as exc:
        validate_create_payload({})
    assert set(exc.value.errors) == {"type", "recipient", "message"}


@pytest.mark.unit
def test_invalid_email_rejected():
    with pytest.raises(ValidationError) as exc:
        validate_create_payload({"type": "email", "recipient": "not-an-email", "message": "hi"})
    assert "recipient" in exc.value.errors


@pytest.mark.unit
def test_invalid_phone_rejected():
    with pytest.raises(ValidationError) as exc:
        validate_create_payload({"type": "sms", "recipient": "12345", "message": "hi"})
    assert "recipient" in exc.value.errors


@pytest.mark.unit
def test_unknown_type_rejected():
    with pytest.raises(ValidationError) as exc:
        validate_create_payload({"type": "fax", "recipient": "user@example.com", "message": "hi"})
    assert "type" in exc.value.errors


@pytest.mark.unit
def test_email_normalized_and_returned():
    out = validate_create_payload(
        {"type": "EMAIL", "recipient": "User@Example.COM", "message": "hi", "subject": "s"}
    )
    assert out["type"] == "email"
    assert out["recipient"].lower().endswith("@example.com")
    assert out["subject"] == "s"


@pytest.mark.unit
def test_telegram_username_accepted():
    out = validate_create_payload({"type": "telegram", "recipient": "@some_user", "message": "hi"})
    assert out["recipient"] == "@some_user"
