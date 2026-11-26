from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from backend.app.domain.models.enums import ABCClass


class PartCompatibilityBase(BaseModel):
    brand: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)
    year_range: Optional[str] = Field(default=None, max_length=20)


class PartCompatibilityCreate(PartCompatibilityBase):
    pass


class PartCompatibilityResponse(PartCompatibilityBase):
    id: int
    part_id: int
    created_date: datetime

    model_config = ConfigDict(from_attributes=True)


class PartBase(BaseModel):
    part_code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=150)
    oem_code: Optional[str] = Field(default=None, max_length=50)
    unit: str = Field(default="Piece", min_length=1, max_length=20)
    min_stock: int = Field(default=0, ge=0)
    reorder_point: int = Field(default=0, ge=0)
    current_stock: int = Field(default=0, ge=0)
    purchase_price: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    sale_price: Decimal = Field(default=Decimal("0.00"), ge=Decimal("0.00"))
    shelf_location: Optional[str] = Field(default=None, max_length=50)
    default_supplier_id: Optional[int] = Field(default=None, gt=0)


class PartCreate(PartBase):
    compatibilities: List[PartCompatibilityCreate] = Field(default_factory=list)


class PartUpdate(BaseModel):
    part_code: Optional[str] = Field(default=None, min_length=1, max_length=50)
    name: Optional[str] = Field(default=None, min_length=1, max_length=150)
    oem_code: Optional[str] = Field(default=None, max_length=50)
    unit: Optional[str] = Field(default=None, min_length=1, max_length=20)
    min_stock: Optional[int] = Field(default=None, ge=0)
    reorder_point: Optional[int] = Field(default=None, ge=0)
    purchase_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    sale_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))
    shelf_location: Optional[str] = Field(default=None, max_length=50)
    default_supplier_id: Optional[int] = Field(default=None, gt=0)


class PartResponse(PartBase):
    id: int
    abc_class: Optional[ABCClass] = None
    default_supplier_name: Optional[str] = None
    compatibilities: List[PartCompatibilityResponse] = Field(default_factory=list)
    created_date: datetime
    updated_date: datetime

    model_config = ConfigDict(from_attributes=True)