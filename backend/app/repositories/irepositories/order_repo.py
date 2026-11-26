from abc import abstractmethod
from typing import List, Optional, Set
from backend.app.domain.models.enums import OrderStatus
from backend.app.domain.models.order import Order
from backend.app.repositories.irepositories.base_repo import IBaseRepository


class IOrderRepository(IBaseRepository[Order]):
    @abstractmethod
    def get_by_id_with_items(self, order_id: int) -> Optional[Order]:
        pass

    @abstractmethod
    def get_all_with_items(
        self,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        pass

    @abstractmethod
    def get_open_order_part_ids(self) -> Set[int]:
        pass

    @abstractmethod
    def count_open_orders(self) -> int:
        pass