from datetime import datetime, timezone
from typing import List, Optional
from backend.app.domain.models.enums import MovementType
from backend.app.domain.models.stock_movement import StockMovement
from backend.app.domain.schemas.stock_movement import StockMovementCreate
from backend.app.repositories.irepositories.movement_repo import IMovementRepository
from backend.app.repositories.irepositories.order_repo import IOrderRepository
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.services.exceptions import BadRequestError, NotFoundError


class MovementService:
    def __init__(
        self,
        movement_repo: IMovementRepository,
        part_repo: IPartRepository,
        order_repo: IOrderRepository,
    ) -> None:
        self.movement_repo = movement_repo
        self.part_repo = part_repo
        self.order_repo = order_repo

    def list_movements(
        self,
        part_id: Optional[int] = None,
        movement_type: Optional[MovementType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[StockMovement]:
        return self.movement_repo.get_filtered(
            part_id=part_id,
            movement_type=movement_type,
            skip=skip,
            limit=limit,
        )

    def record_movement(
        self,
        data: StockMovementCreate,
        user_id: int,
    ) -> StockMovement:
        part = self.part_repo.get_by_id(data.part_id)
        if part is None:
            raise NotFoundError("Part not found")

        if data.order_id is not None:
            order = self.order_repo.get_by_id(data.order_id)
            if order is None:
                raise NotFoundError("Referenced order not found")

        if data.movement_type in (MovementType.IN, MovementType.RETURN):
            delta = data.quantity
        elif data.movement_type in (MovementType.SERVICE_USE, MovementType.SALE):
            delta = -data.quantity
        else:
            delta = data.quantity

        new_stock = part.current_stock + delta
        if new_stock < 0:
            raise BadRequestError("Insufficient stock for this operation")

        part.current_stock = new_stock
        self.part_repo.update(part, commit=False)

        movement = StockMovement(
            part_id=part.id,
            user_id=user_id,
            order_id=data.order_id,
            movement_type=data.movement_type,
            quantity=data.quantity,
            movement_date=datetime.now(timezone.utc),
            note=data.note.strip() if data.note else None,
        )
        created = self.movement_repo.create(movement, commit=True)
        loaded = self.movement_repo.get_by_id(created.id)
        return loaded if loaded is not None else created