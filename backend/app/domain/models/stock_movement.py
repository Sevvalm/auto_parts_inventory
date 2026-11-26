from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity
from backend.app.domain.models.enums import MovementType

if TYPE_CHECKING:
    from backend.app.domain.models.order import Order
    from backend.app.domain.models.part import Part
    from backend.app.domain.models.user import User


class StockMovement(BaseEntity):
    __tablename__ = "stock_movements"

    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    order_id: Mapped[Optional[int]] = mapped_column(ForeignKey("orders.id"), nullable=True)
    movement_type: Mapped[MovementType] = mapped_column(
        SQLEnum(MovementType, native_enum=False, length=20),
        nullable=False,
    )
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    movement_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    part: Mapped["Part"] = relationship(
        "Part",
        back_populates="stock_movements",
    )
    user: Mapped["User"] = relationship(
        "User",
        back_populates="stock_movements",
    )
    order: Mapped[Optional["Order"]] = relationship(
        "Order",
        back_populates="stock_movements",
    )

    @property
    def part_code(self) -> Optional[str]:
        return self.part.part_code if self.part else None

    @property
    def part_name(self) -> Optional[str]:
        return self.part.name if self.part else None

    @property
    def user_full_name(self) -> Optional[str]:
        return f"{self.user.name} {self.user.surname}" if self.user else None