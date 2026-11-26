from abc import abstractmethod
from typing import Optional
from backend.app.domain.models.user import User
from backend.app.repositories.irepositories.base_repo import IBaseRepository


class IUserRepository(IBaseRepository[User]):
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    def count_active(self) -> int:
        pass