from typing import List
from backend.app.core.security import hash_password
from backend.app.domain.models.user import User
from backend.app.domain.schemas.user import (
    AdminResetPasswordRequest,
    UserCreate,
    UserUpdate,
)
from backend.app.repositories.irepositories.user_repo import IUserRepository
from backend.app.services.exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
)


class UserService:
    def __init__(self, user_repo: IUserRepository) -> None:
        self.user_repo = user_repo

    def list_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        return self.user_repo.get_all(skip=skip, limit=limit)

    def get_user(self, user_id: int) -> User:
        user = self.user_repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    def create_user(self, data: UserCreate) -> User:
        existing = self.user_repo.get_by_email(data.email)
        if existing is not None:
            raise ConflictError("Email is already registered")

        user = User(
            name=data.name.strip(),
            surname=data.surname.strip(),
            email=data.email,
            role=data.role,
            password_hash=hash_password(data.password),
        )
        return self.user_repo.create(user)

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user(user_id)

        if data.email is not None and data.email != user.email:
            existing = self.user_repo.get_by_email(data.email)
            if existing is not None:
                raise ConflictError("Email is already registered")
            user.email = data.email

        if data.name is not None:
            user.name = data.name.strip()
        if data.surname is not None:
            user.surname = data.surname.strip()
        if data.role is not None:
            user.role = data.role

        return self.user_repo.update(user)

    def reset_password(self, user_id: int, data: AdminResetPasswordRequest) -> User:
        user = self.get_user(user_id)
        user.password_hash = hash_password(data.new_password)
        return self.user_repo.update(user)

    def delete_user(self, user_id: int, current_admin_id: int) -> None:
        if user_id == current_admin_id:
            raise BadRequestError("You cannot delete your own account")
        user = self.get_user(user_id)
        self.user_repo.soft_delete(user)