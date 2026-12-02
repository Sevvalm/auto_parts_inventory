import re
from typing import Annotated, Any, Optional
from pydantic import AfterValidator, BaseModel, BeforeValidator

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def strip_string_before(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip()
    return value


def normalize_optional_string_before(value: Any) -> Any:
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned if cleaned else None
    return value


def validate_required_email_value(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError("Email must be a valid string")
    normalized = value.strip().lower()
    if not EMAIL_REGEX.match(normalized):
        raise ValueError("Invalid email format")
    return normalized


def validate_optional_required_email_value(value: Any) -> Optional[str]:
    if value is None:
        return None
    return validate_required_email_value(value)


def validate_optional_nullable_email_value(value: Any) -> Optional[str]:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Email must be a valid string")
    normalized = value.strip().lower()
    if normalized == "":
        return None
    if not EMAIL_REGEX.match(normalized):
        raise ValueError("Invalid email format")
    return normalized


def validate_non_empty_password(value: str) -> str:
    if not value.strip():
        raise ValueError("Password cannot be empty or whitespace only")
    return value


def validate_new_password(value: Any) -> str:
    if not isinstance(value, str):
        raise ValueError("Password must be a valid string")
    if not value.strip():
        raise ValueError("Password cannot be empty or whitespace only")
    if value != value.strip():
        raise ValueError("Password cannot start or end with whitespace")
    return value


def ensure_fields_provided(model: BaseModel) -> None:
    if not model.model_fields_set:
        raise ValueError("At least one field must be provided for update")


CleanStr = Annotated[str, BeforeValidator(strip_string_before)]
OptionalCleanStr = Annotated[
    Optional[str], BeforeValidator(normalize_optional_string_before)
]
RequiredEmailStr = Annotated[str, BeforeValidator(validate_required_email_value)]
OptionalRequiredEmailStr = Annotated[
    Optional[str], BeforeValidator(validate_optional_required_email_value)
]
OptionalNullableEmailStr = Annotated[
    Optional[str], BeforeValidator(validate_optional_nullable_email_value)
]
LoginPasswordStr = Annotated[str, AfterValidator(validate_non_empty_password)]
NewPasswordStr = Annotated[str, BeforeValidator(validate_new_password)]