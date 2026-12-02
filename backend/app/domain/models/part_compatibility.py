from typing import TYPE_CHECKING, Optional

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.domain.models.base import BaseEntity

if TYPE_CHECKING:
    from backend.app.domain.models.part import Part


class PartCompatibility(BaseEntity):
    __tablename__ = "part_compatibilities"
    __table_args__ = (
        CheckConstraint(
            "length(trim(brand)) > 0",
            name="ck_part_compatibilities_brand_non_empty",
        ),
        CheckConstraint(
            "length(trim(model)) > 0",
            name="ck_part_compatibilities_model_non_empty",
        ),
    )

    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id"), nullable=False)
    brand: Mapped[str] = mapped_column(String(80), nullable=False)
    model: Mapped[str] = mapped_column(String(80), nullable=False)
    year_range: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    part: Mapped["Part"] = relationship(
        "Part",
        back_populates="compatibilities",
    )