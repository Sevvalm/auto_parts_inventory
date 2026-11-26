from fastapi import APIRouter, Depends

from backend.app.api.dependencies import get_auth_service, get_current_user
from backend.app.domain.models.user import User
from backend.app.domain.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    TokenResponse,
)
from backend.app.domain.schemas.user import UserResponse
from backend.app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service),
):
    return auth_service.login(data.email, data.password)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/change-password")
def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
):
    auth_service.change_password(current_user, data)
    return {"message": "Password updated successfully"}