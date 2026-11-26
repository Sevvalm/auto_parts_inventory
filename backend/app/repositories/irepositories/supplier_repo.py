from abc import abstractmethod
from typing import List, Optional
from backend.app.domain.models.supplier import Supplier
from backend.app.repositories.irepositories.base_repo import IBaseRepository


class ISupplierRepository(IBaseRepository[Supplier]):
    @abstractmethod
    def search(
        self,
        query: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Supplier]:
        pass