from abc import abstractmethod
from typing import List, Optional
from backend.app.domain.models.part import Part
from backend.app.domain.models.part_compatibility import PartCompatibility
from backend.app.repositories.irepositories.base_repo import IBaseRepository


class IPartRepository(IBaseRepository[Part]):
    @abstractmethod
    def get_by_part_code(self, part_code: str) -> Optional[Part]:
        pass

    @abstractmethod
    def get_all_active(self) -> List[Part]:
        pass

    @abstractmethod
    def search(
        self,
        query: Optional[str] = None,
        brand: Optional[str] = None,
        model: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Part]:
        pass

    @abstractmethod
    def add_compatibility(
        self,
        compatibility: PartCompatibility,
        commit: bool = True,
    ) -> PartCompatibility:
        pass

    @abstractmethod
    def get_compatibility_by_id(
        self,
        compatibility_id: int,
    ) -> Optional[PartCompatibility]:
        pass

    @abstractmethod
    def remove_compatibility(
        self,
        compatibility: PartCompatibility,
        commit: bool = True,
    ) -> None:
        pass