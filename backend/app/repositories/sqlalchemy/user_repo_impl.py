from typing import Optional
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from backend.app.domain.models.user import User
from backend.app.repositories.irepositories.user_repo import IUserRepository
from backend.app.repositories.sqlalchemy.base_repo_impl import SQLAlchemyBaseRepository


class SQLAlchemyUserRepository(SQLAlchemyBaseRepository[User], IUserRepository):
    def __init__(self, db: Session) -> None:
        super().__init__(db, User)

    def get_by_email(self, email: str) -> Optional[User]:
        normalized = email.strip().lower()
        stmt = select(User).where(
            User.email == normalized,
            User.deleted_date.is_(None),
        )
        return self.db.scalars(stmt).first()

    def count_active(self) -> int:
        stmt = select(func.count(User.id)).where(User.deleted_date.is_(None))
        result = self.db.scalar(stmt)
        return int(result or 0)