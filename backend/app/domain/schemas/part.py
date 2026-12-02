from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.domain.models.enums import ABCClass
from backend.app.domain.schemas.validators import (
    CleanStr,
    OptionalCleanStr,
    ensure_fields_provided,
)


class PartCompatibilityBase(BaseModel):
    brand: CleanStr = Field(min_length=1, max_length=80)
    model: CleanStr = Field(min_length=1, max_length=80)
    year_range: OptionalCleanStr = Field(default=None, max_length=20)


class PartCompatibilityCreate(PartCompatibilityBase):
    pass


class PartCompatibilityResponse(PartCompatibilityBase):
    id: int
    part_id: int
    created_date: datetime

    model_config = ConfigDict(from_attributes=True)


class PartBase(BaseModel):
    part_code: CleanStr = Field(min_length=1, max_length=50)
    name: CleanStr = Field(min_length=1, max_length=150)
    oem_code: OptionalCleanStr = Field(default=None, max_length=50)
    unit: CleanStr = Field(default="Piece", min_length=1, max_length=20)
    min_stock: int = Field(default=0, ge=0)
    reorder_point: int = Field(default=0, ge=0)
    current_stock: int = Field(default=0, ge=0)
    purchase_price: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    sale_price: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    shelf_location: OptionalCleanStr = Field(default=None, max_length=50)
    default_supplier_id: Optional[int] = Field(default=None, gt=0)


class PartCreate(PartBase):
    compatibilities: List[PartCompatibilityCreate] = Field(default_factory=list)


class PartUpdate(BaseModel):
    part_code: Optional[CleanStr] = Field(default=None, min_length=1, max_length=50)
    name: Optional[CleanStr] = Field(default=None, min_length=1, max_length=150)
    oem_code: OptionalCleanStr = Field(default=None, max_length=50)
    unit: Optional[CleanStr] = Field(default=None, min_length=1, max_length=20)
    min_stock: Optional[int] = Field(default=None, ge=0)
    reorder_point: Optional[int] = Field(default=None, ge=0)
    purchase_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    sale_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    shelf_location: OptionalCleanStr = Field(default=None, max_length=50)
    default_supplier_id: Optional[int] = Field(default=None, gt=0)

    @model_validator(mode="after")
    def validate_update_payload(self) -> "PartUpdate":
        ensure_fields_provided(self)
        non_nullable_fields = (
            "part_code",
            "name",
            "unit",
            "min_stock",
            "reorder_point",
            "purchase_price",
            "sale_price",
        )
        for field_name in non_nullable_fields:
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class PartResponse(PartBase):
    id: int
    abc_class: Optional[ABCClass] = None
    default_supplier_name: Optional[str] = None
    compatibilities: List[PartCompatibilityResponse] = Field(default_factory=list)
    created_date: datetime
    updated_date: datetime

    model_config = ConfigDict(from_attributes=True)