from pydantic import BaseModel, Field, model_validator
from backend.app.domain.schemas.user import UserResponse
from backend.app.domain.schemas.validators import (
    LoginPasswordStr,
    NewPasswordStr,
    RequiredEmailStr,
)


class LoginRequest(BaseModel):
    email: RequiredEmailStr = Field(min_length=5, max_length=150)
    password: LoginPasswordStr = Field(min_length=1, max_length=100)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ChangePasswordRequest(BaseModel):
    current_password: LoginPasswordStr = Field(min_length=1, max_length=100)
    new_password: NewPasswordStr = Field(min_length=6, max_length=100)

    @model_validator(mode="after")
    def validate_different_password(self) -> "ChangePasswordRequest":
        if self.current_password == self.new_password:
            raise ValueError("New password must be different from current password")
        return self