from typing import List
from backend.app.core.security import hash_password
from backend.app.domain.models.enums import UserRole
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
        name = data.name.strip()
        surname = data.surname.strip()
        email = data.email.strip().lower()

        if not name or not surname or not email:
            raise BadRequestError("Name, surname, and email cannot be empty")

        if not data.password.strip() or len(data.password) < 6:
            raise BadRequestError("Password must be at least 6 non-whitespace characters")

        existing = self.user_repo.get_by_email(email)
        if existing is not None:
            raise ConflictError("Email is already registered")

        user = User(
            name=name,
            surname=surname,
            email=email,
            role=data.role,
            password_hash=hash_password(data.password),
        )
        return self.user_repo.create(user)

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user(user_id)

        if data.email is not None:
            normalized_email = data.email.strip().lower()
            if not normalized_email:
                raise BadRequestError("Email cannot be empty")
            if normalized_email != user.email:
                existing = self.user_repo.get_by_email(normalized_email)
                if existing is not None:
                    raise ConflictError("Email is already registered")
                user.email = normalized_email

        if data.name is not None:
            cleaned_name = data.name.strip()
            if not cleaned_name:
                raise BadRequestError("Name cannot be empty")
            user.name = cleaned_name

        if data.surname is not None:
            cleaned_surname = data.surname.strip()
            if not cleaned_surname:
                raise BadRequestError("Surname cannot be empty")
            user.surname = cleaned_surname

        if data.role is not None and data.role != user.role:
            if user.role == UserRole.ADMIN:
                active_users = self.user_repo.get_all(skip=0, limit=1000)
                active_admins = [u for u in active_users if u.role == UserRole.ADMIN]
                if len(active_admins) <= 1:
                    raise BadRequestError("Cannot change the role of the last active admin")
            user.role = data.role

        return self.user_repo.update(user)

    def reset_password(self, user_id: int, data: AdminResetPasswordRequest) -> User:
        user = self.get_user(user_id)
        if not data.new_password.strip() or len(data.new_password) < 6:
            raise BadRequestError("Password must be at least 6 non-whitespace characters")
        user.password_hash = hash_password(data.new_password)
        return self.user_repo.update(user)

    def delete_user(self, user_id: int, current_admin_id: int) -> None:
        if user_id == current_admin_id:
            raise BadRequestError("You cannot delete your own account")
        user = self.get_user(user_id)
        self.user_repo.soft_delete(user)