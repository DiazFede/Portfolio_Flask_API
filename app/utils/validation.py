from datetime import date


class ValidationError(Exception):
    pass


def require_text(value, field_name: str, min_length: int = 1) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a string.")

    normalized = value.strip()
    if len(normalized) < min_length:
        raise ValidationError(f"{field_name} must be at least {min_length} characters.")

    return normalized


def require_positive_number(value, field_name: str) -> float:
    try:
        amount = float(value)
    except (TypeError, ValueError) as error:
        raise ValidationError(f"{field_name} must be a number.") from error

    if amount <= 0:
        raise ValidationError(f"{field_name} must be greater than zero.")

    return amount


def require_iso_date(value, field_name: str) -> date:
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a valid ISO date.")

    try:
        return date.fromisoformat(value)
    except ValueError as error:
        raise ValidationError(f"{field_name} must be a valid ISO date.") from error
