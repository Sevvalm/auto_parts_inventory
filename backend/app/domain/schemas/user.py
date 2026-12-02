from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.domain.models.enums import UserRole
from backend.app.domain.schemas.validators import (
    CleanStr,
    NewPasswordStr,
    OptionalRequiredEmailStr,
    RequiredEmailStr,
    ensure_fields_provided,
)


class UserBase(BaseModel):
    name: CleanStr = Field(min_length=1, max_length=100)
    surname: CleanStr = Field(min_length=1, max_length=100)
    email: RequiredEmailStr = Field(min_length=5, max_length=150)
    role: UserRole


class UserCreate(UserBase):
    password: NewPasswordStr = Field(min_length=6, max_length=100)


class UserUpdate(BaseModel):
    name: Optional[CleanStr] = Field(default=None, min_length=1, max_length=100)
    surname: Optional[CleanStr] = Field(default=None, min_length=1, max_length=100)
    email: OptionalRequiredEmailStr = Field(default=None, min_length=5, max_length=150)
    role: Optional[UserRole] = None

    @model_validator(mode="after")
    def validate_update_payload(self) -> "UserUpdate":
        ensure_fields_provided(self)
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class AdminResetPasswordRequest(BaseModel):
    new_password: NewPasswordStr = Field(min_length=6, max_length=100)


class UserResponse(UserBase):
    id: int
    created_date: datetime
    updated_date: datetime

    model_config = ConfigDict(from_attributes=True)