from typing import List, Optional, Set
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from backend.app.domain.models.enums import OrderStatus
from backend.app.domain.models.order import Order, OrderItem
from backend.app.repositories.irepositories.order_repo import IOrderRepository
from backend.app.repositories.sqlalchemy.base_repo_impl import SQLAlchemyBaseRepository


class SQLAlchemyOrderRepository(SQLAlchemyBaseRepository[Order], IOrderRepository):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Order)

    def get_by_id_with_items(self, order_id: int) -> Optional[Order]:
        stmt = (
            select(Order)
            .options(
                selectinload(Order.supplier),
                selectinload(Order.creator),
                selectinload(Order.approver),
                selectinload(
                    Order.items.and_(OrderItem.deleted_date.is_(None))
                ).selectinload(OrderItem.part),
            )
            .where(Order.id == order_id, Order.deleted_date.is_(None))
        )
        return self.db.scalars(stmt).first()

    def get_all_with_items(
        self,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        stmt = (
            select(Order)
            .options(
                selectinload(Order.supplier),
                selectinload(Order.creator),
                selectinload(Order.approver),
                selectinload(
                    Order.items.and_(OrderItem.deleted_date.is_(None))
                ).selectinload(OrderItem.part),
            )
            .where(Order.deleted_date.is_(None))
        )
        if status is not None:
            stmt = stmt.where(Order.status == status)
        stmt = stmt.order_by(Order.created_date.desc()).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def get_open_order_part_ids(self) -> Set[int]:
        open_statuses = [OrderStatus.PLACED, OrderStatus.PARTIALLY_DELIVERED]
        stmt = (
            select(OrderItem.part_id)
            .join(Order, Order.id == OrderItem.order_id)
            .where(
                Order.deleted_date.is_(None),
                OrderItem.deleted_date.is_(None),
                Order.status.in_(open_statuses),
                OrderItem.received_quantity < OrderItem.quantity,
            )
            .distinct()
        )
        return set(self.db.scalars(stmt).all())

    def count_open_orders(self) -> int:
        open_statuses = [OrderStatus.PLACED, OrderStatus.PARTIALLY_DELIVERED]
        stmt = select(func.count(Order.id)).where(
            Order.deleted_date.is_(None),
            Order.status.in_(open_statuses),
        )
        result = self.db.scalar(stmt)
        return int(result or 0)