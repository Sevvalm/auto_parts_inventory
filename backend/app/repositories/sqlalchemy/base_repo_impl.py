from datetime import datetime, timezone
from typing import Generic, List, Optional, Type, TypeVar
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.domain.models.base import BaseEntity
from backend.app.repositories.irepositories.base_repo import IBaseRepository

ModelType = TypeVar("ModelType", bound=BaseEntity)


class SQLAlchemyBaseRepository(IBaseRepository[ModelType], Generic[ModelType]):
    def __init__(self, db: Session, model: Type[ModelType]) -> None:
        self.db = db
        self.model = model

    def get_by_id(self, entity_id: int) -> Optional[ModelType]:
        stmt = select(self.model).where(
            self.model.id == entity_id,
            self.model.deleted_date.is_(None),
        )
        return self.db.scalars(stmt).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        stmt = (
            select(self.model)
            .where(self.model.deleted_date.is_(None))
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(stmt).all())

    def create(self, entity: ModelType, commit: bool = True) -> ModelType:
        self.db.add(entity)
        if commit:
            self.db.commit()
            self.db.refresh(entity)
        else:
            self.db.flush()
        return entity

    def update(self, entity: ModelType, commit: bool = True) -> ModelType:
        self.db.add(entity)
        if commit:
            self.db.commit()
            self.db.refresh(entity)
        else:
            self.db.flush()
        return entity

    def soft_delete(self, entity: ModelType, commit: bool = True) -> None:
        entity.deleted_date = datetime.now(timezone.utc)
        self.db.add(entity)
        if commit:
            self.db.commit()
        else:
            self.db.flush()

    def commit(self) -> None:
        self.db.commit()