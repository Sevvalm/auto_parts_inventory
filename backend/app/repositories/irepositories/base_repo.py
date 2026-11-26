from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar
from backend.app.domain.models.base import BaseEntity

ModelType = TypeVar("ModelType", bound=BaseEntity)


class IBaseRepository(ABC, Generic[ModelType]):
    @abstractmethod
    def get_by_id(self, entity_id: int) -> Optional[ModelType]:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        pass

    @abstractmethod
    def create(self, entity: ModelType, commit: bool = True) -> ModelType:
        pass

    @abstractmethod
    def update(self, entity: ModelType, commit: bool = True) -> ModelType:
        pass

    @abstractmethod
    def soft_delete(self, entity: ModelType, commit: bool = True) -> None:
        pass

    @abstractmethod
    def commit(self) -> None:
        pass