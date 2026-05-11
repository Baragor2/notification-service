import phonenumbers
from email_validator import EmailNotValidError, validate_email

from app.models import NotificationType


class ValidationError(Exception):
    def __init__(self, errors: dict | str):
        if isinstance(errors, str):
            errors = {"_": errors}
        self.errors = errors
        super().__init__(str(errors))


REQUIRED_FIELDS = ("type", "recipient", "message")
MAX_SUBJECT_LEN = 255
MAX_MESSAGE_LEN = 10_000


def _validate_email(value: str) -> str:
    try:
        result = validate_email(value, check_deliverability=False)
        return result.normalized
    except EmailNotValidError as exc:
        raise ValidationError({"recipient": f"invalid email: {exc}"}) from exc


def _validate_phone(value: str) -> str:
    try:
        parsed = phonenumbers.parse(value, None)
    except phonenumbers.NumberParseException as exc:
        raise ValidationError({"recipient": f"invalid phone: {exc}"}) from exc
    if not phonenumbers.is_valid_number(parsed):
        raise ValidationError({"recipient": "invalid phone number"})
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def _validate_telegram(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValidationError({"recipient": "empty telegram recipient"})
    if value.lstrip("-").isdigit():
        return value
    handle = value[1:] if value.startswith("@") else value
    if not (5 <= len(handle) <= 32) or not all(c.isalnum() or c == "_" for c in handle):
        raise ValidationError({"recipient": "invalid telegram username or chat_id"})
    return "@" + handle


def validate_create_payload(data: dict | None) -> dict:
    if not isinstance(data, dict):
        raise ValidationError("request body must be a JSON object")

    errors: dict[str, str] = {}
    for field in REQUIRED_FIELDS:
        value = data.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            errors[field] = "field is required"
    if errors:
        raise ValidationError(errors)

    ntype = str(data["type"]).lower().strip()
    if ntype not in NotificationType.ALL:
        raise ValidationError({"type": f"must be one of {NotificationType.ALL}"})

    recipient = str(data["recipient"]).strip()
    if ntype == NotificationType.EMAIL:
        recipient = _validate_email(recipient)
    elif ntype == NotificationType.SMS:
        recipient = _validate_phone(recipient)
    elif ntype == NotificationType.TELEGRAM:
        recipient = _validate_telegram(recipient)

    subject = data.get("subject")
    if subject is not None:
        subject = str(subject)
        if len(subject) > MAX_SUBJECT_LEN:
            raise ValidationError({"subject": f"max length {MAX_SUBJECT_LEN}"})

    message = str(data["message"])
    if len(message) > MAX_MESSAGE_LEN:
        raise ValidationError({"message": f"max length {MAX_MESSAGE_LEN}"})

    channel_data = data.get("channel_data")
    if channel_data is not None and not isinstance(channel_data, (dict, list, str)):
        raise ValidationError({"channel_data": "must be object, array or string"})

    return {
        "type": ntype,
        "recipient": recipient,
        "subject": subject,
        "message": message,
        "channel_data": channel_data,
    }
