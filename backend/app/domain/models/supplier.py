from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity

if TYPE_CHECKING:
    from backend.app.domain.models.order import Order
    from backend.app.domain.models.part import Part


class Supplier(BaseEntity):
    __tablename__ = "suppliers"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0", name="ck_suppliers_name_non_empty"),
        CheckConstraint(
            "avg_lead_time_days >= 1 AND avg_lead_time_days <= 365",
            name="ck_suppliers_lead_time_range",
        ),
    )

    name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    avg_lead_time_days: Mapped[int] = mapped_column(Integer, nullable=False, default=3)

    parts: Mapped[List["Part"]] = relationship(
        "Part",
        back_populates="default_supplier",
    )
    orders: Mapped[List["Order"]] = relationship(
        "Order",
        back_populates="supplier",
    )