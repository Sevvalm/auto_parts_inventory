from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity
from backend.app.domain.models.enums import OrderStatus

if TYPE_CHECKING:
    from backend.app.domain.models.part import Part
    from backend.app.domain.models.stock_movement import StockMovement
    from backend.app.domain.models.supplier import Supplier
    from backend.app.domain.models.user import User


class Order(BaseEntity):
    __tablename__ = "orders"

    supplier_id: Mapped[int] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    approved_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(OrderStatus, native_enum=False, length=30),
        nullable=False,
        default=OrderStatus.DRAFT,
    )
    order_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    supplier: Mapped["Supplier"] = relationship(
        "Supplier",
        back_populates="orders",
    )
    creator: Mapped["User"] = relationship(
        "User",
        foreign_keys=[created_by],
        back_populates="created_orders",
    )
    approver: Mapped[Optional["User"]] = relationship(
        "User",
        foreign_keys=[approved_by],
        back_populates="approved_orders",
    )
    items: Mapped[List["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
    )
    stock_movements: Mapped[List["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="order",
    )

    @property
    def supplier_name(self) -> Optional[str]:
        return self.supplier.name if self.supplier else None

    @property
    def created_by_name(self) -> Optional[str]:
        return f"{self.creator.name} {self.creator.surname}" if self.creator else None

    @property
    def approved_by_name(self) -> Optional[str]:
        return f"{self.approver.name} {self.approver.surname}" if self.approver else None


class OrderItem(BaseEntity):
    __tablename__ = "order_items"

    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False)
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    received_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="items",
    )
    part: Mapped["Part"] = relationship(
        "Part",
        back_populates="order_items",
    )

    @property
    def part_code(self) -> Optional[str]:
        return self.part.part_code if self.part else None

    @property
    def part_name(self) -> Optional[str]:
        return self.part.name if self.part else None