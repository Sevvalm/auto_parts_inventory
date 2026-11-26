from datetime import datetime
from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from backend.app.domain.models.enums import OrderStatus


class OrderItemCreate(BaseModel):
    part_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    unit_price: Optional[Decimal] = Field(default=None, ge=Decimal("0.00"))


class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    part_id: int
    part_code: Optional[str] = None
    part_name: Optional[str] = None
    quantity: int
    received_quantity: int
    unit_price: Decimal

    model_config = ConfigDict(from_attributes=True)


class OrderCreate(BaseModel):
    supplier_id: int = Field(gt=0)
    items: List[OrderItemCreate] = Field(min_length=1)


class OrderReceiveItem(BaseModel):
    order_item_id: int = Field(gt=0)
    received_quantity: int = Field(gt=0)


class OrderReceiveRequest(BaseModel):
    items: List[OrderReceiveItem] = Field(min_length=1)


class OrderResponse(BaseModel):
    id: int
    supplier_id: int
    supplier_name: Optional[str] = None
    created_by: int
    created_by_name: Optional[str] = None
    approved_by: Optional[int] = None
    approved_by_name: Optional[str] = None
    status: OrderStatus
    order_date: Optional[datetime] = None
    created_date: datetime
    updated_date: datetime
    items: List[OrderItemResponse] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)