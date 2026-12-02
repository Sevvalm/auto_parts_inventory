from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import CheckConstraint, ForeignKey, Index, Integer, Numeric, String, text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity
from backend.app.domain.models.enums import ABCClass

if TYPE_CHECKING:
    from backend.app.domain.models.order import OrderItem
    from backend.app.domain.models.part_compatibility import PartCompatibility
    from backend.app.domain.models.stock_movement import StockMovement
    from backend.app.domain.models.supplier import Supplier


class Part(BaseEntity):
    __tablename__ = "parts"
    __table_args__ = (
        Index(
            "ix_parts_active_part_code",
            "part_code",
            unique=True,
            sqlite_where=text("deleted_date IS NULL"),
            postgresql_where=text("deleted_date IS NULL"),
        ),
        CheckConstraint("length(trim(part_code)) > 0", name="ck_parts_code_non_empty"),
        CheckConstraint("length(trim(name)) > 0", name="ck_parts_name_non_empty"),
        CheckConstraint("length(trim(unit)) > 0", name="ck_parts_unit_non_empty"),
        CheckConstraint(
            "min_stock >= 0 AND reorder_point >= 0 AND current_stock >= 0",
            name="ck_parts_stock_non_negative",
        ),
        CheckConstraint(
            "purchase_price >= 0 AND sale_price >= 0",
            name="ck_parts_price_non_negative",
        ),
    )

    part_code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    oem_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="Piece")
    min_stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reorder_point: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    current_stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
    )
    sale_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
    )
    shelf_location: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    abc_class: Mapped[Optional[ABCClass]] = mapped_column(
        SQLEnum(ABCClass, native_enum=False, length=1),
        nullable=True,
    )
    default_supplier_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("suppliers.id"),
        nullable=True,
    )

    default_supplier: Mapped[Optional["Supplier"]] = relationship(
        "Supplier",
        back_populates="parts",
    )
    compatibilities: Mapped[List["PartCompatibility"]] = relationship(
        "PartCompatibility",
        back_populates="part",
    )
    stock_movements: Mapped[List["StockMovement"]] = relationship(
        "StockMovement",
        back_populates="part",
    )
    order_items: Mapped[List["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="part",
    )

    @property
    def default_supplier_name(self) -> Optional[str]:
        return self.default_supplier.name if self.default_supplier else None