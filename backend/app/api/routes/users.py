from typing import List

from fastapi import APIRouter, Depends, Query, status

from backend.app.api.dependencies import get_user_service, require_roles
from backend.app.domain.models.enums import UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.user import (
    AdminResetPasswordRequest,
    UserCreate,
    UserResponse,
    UserUpdate,
)
from backend.app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=List[UserResponse])
def list_users(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.list_users(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.get_user(user_id)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.create_user(data)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserUpdate,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    return user_service.update_user(user_id, data)


@router.patch("/{user_id}/reset-password")
def reset_user_password(
    user_id: int,
    data: AdminResetPasswordRequest,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    user_service.reset_password(user_id, data)
    return {"message": "User password reset successfully"}


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    user_service: UserService = Depends(get_user_service),
):
    user_service.delete_user(user_id, current_user.id)