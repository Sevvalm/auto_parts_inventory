from abc import abstractmethod
from datetime import datetime
from typing import Dict, List, Optional
from backend.app.domain.models.enums import MovementType
from backend.app.domain.models.stock_movement import StockMovement
from backend.app.repositories.irepositories.base_repo import IBaseRepository


class IMovementRepository(IBaseRepository[StockMovement]):
    @abstractmethod
    def get_filtered(
        self,
        part_id: Optional[int] = None,
        movement_type: Optional[MovementType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[StockMovement]:
        pass

    @abstractmethod
    def get_outgoing_since(self, since_date: datetime) -> List[StockMovement]:
        pass

    @abstractmethod
    def get_last_outgoing_dates(self) -> Dict[int, datetime]:
        pass