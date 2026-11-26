from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from backend.app.domain.models.enums import MovementType
from backend.app.domain.models.stock_movement import StockMovement
from backend.app.repositories.irepositories.movement_repo import IMovementRepository
from backend.app.repositories.sqlalchemy.base_repo_impl import SQLAlchemyBaseRepository


class SQLAlchemyMovementRepository(
    SQLAlchemyBaseRepository[StockMovement], IMovementRepository
):
    def __init__(self, db: Session) -> None:
        super().__init__(db, StockMovement)

    def get_by_id(self, entity_id: int) -> Optional[StockMovement]:
        stmt = (
            select(StockMovement)
            .options(
                selectinload(StockMovement.part),
                selectinload(StockMovement.user),
            )
            .where(
                StockMovement.id == entity_id,
                StockMovement.deleted_date.is_(None),
            )
        )
        return self.db.scalars(stmt).first()

    def get_filtered(
        self,
        part_id: Optional[int] = None,
        movement_type: Optional[MovementType] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[StockMovement]:
        stmt = (
            select(StockMovement)
            .options(
                selectinload(StockMovement.part),
                selectinload(StockMovement.user),
            )
            .where(StockMovement.deleted_date.is_(None))
        )
        if part_id is not None:
            stmt = stmt.where(StockMovement.part_id == part_id)
        if movement_type is not None:
            stmt = stmt.where(StockMovement.movement_type == movement_type)
        stmt = stmt.order_by(StockMovement.movement_date.desc()).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def get_outgoing_since(self, since_date: datetime) -> List[StockMovement]:
        outgoing_types = [MovementType.SERVICE_USE, MovementType.SALE]
        stmt = select(StockMovement).where(
            StockMovement.deleted_date.is_(None),
            StockMovement.movement_type.in_(outgoing_types),
            StockMovement.movement_date >= since_date,
        )
        return list(self.db.scalars(stmt).all())

    def get_last_outgoing_dates(self) -> Dict[int, datetime]:
        outgoing_types = [MovementType.SERVICE_USE, MovementType.SALE]
        stmt = (
            select(StockMovement.part_id, func.max(StockMovement.movement_date))
            .where(
                StockMovement.deleted_date.is_(None),
                StockMovement.movement_type.in_(outgoing_types),
            )
            .group_by(StockMovement.part_id)
        )
        rows = self.db.execute(stmt).all()
        return {part_id: last_date for part_id, last_date in rows}