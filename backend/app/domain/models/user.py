from typing import TYPE_CHECKING, List

from sqlalchemy import CheckConstraint, Index, String, text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity
from backend.app.domain.models.enums import UserRole

if TYPE_CHECKING:
    from backend.app.domain.models.order import Order
    from backend.app.domain.models.stock_movement import StockMovement


class User(BaseEntity):
    __tablename__ = "users"
    __table_args__ = (
        Index(
            "ix_users_active_email",
            "email",
            unique=True,
            sqlite_where=text("deleted_date IS NULL"),
            postgresql_where=text("deleted_date IS NULL"),
        ),
        CheckConstraint("length(trim(name)) > 0", name="ck_users_name_non_empty"),
        CheckConstraint("length(trim(surname)) > 0", name="ck_users_surname_non_empty"),
        CheckConstraint("length(trim(email)) >= 5", name="ck_users_email_non_empty"),
        CheckConstraint(
            "length(trim(password_hash)) > 0", name="ck_users_password_non_empty"
        ),
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(UserRole, native_enum=False, length=30),
        nullable=False,
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)

    stock_movements: Mapped[List["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="user",
    )
    created_orders: Mapped[List["Order"]] = relationship(
        "Order",
        foreign_keys="Order.created_by",
        back_populates="creator",
    )
    approved_orders: Mapped[List["Order"]] = relationship(
        "Order",
        foreign_keys="Order.approved_by",
        back_populates="approver",
    )