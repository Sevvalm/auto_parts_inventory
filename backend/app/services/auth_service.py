from backend.app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.app.domain.models.user import User
from backend.app.domain.schemas.auth import ChangePasswordRequest, TokenResponse
from backend.app.domain.schemas.user import UserResponse
from backend.app.repositories.irepositories.user_repo import IUserRepository
from backend.app.services.exceptions import BadRequestError, UnauthorizedError


class AuthService:
    def __init__(self, user_repo: IUserRepository) -> None:
        self.user_repo = user_repo

    def login(self, email: str, password: str) -> TokenResponse:
        user = self.user_repo.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password")

        token = create_access_token(
            subject=str(user.id),
            role=user.role.value,
        )
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user),
        )

    def change_password(self, current_user: User, data: ChangePasswordRequest) -> None:
        if not verify_password(data.current_password, current_user.password_hash):
            raise BadRequestError("Current password is incorrect")

        current_user.password_hash = hash_password(data.new_password)
        self.user_repo.update(current_user)