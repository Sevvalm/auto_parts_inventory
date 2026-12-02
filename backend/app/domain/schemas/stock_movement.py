from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.domain.models.enums import MovementType
from backend.app.domain.schemas.validators import OptionalCleanStr


class StockMovementCreate(BaseModel):
    part_id: int = Field(gt=0)
    movement_type: MovementType
    quantity: int
    order_id: Optional[int] = Field(default=None, gt=0)
    note: OptionalCleanStr = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def validate_quantity_by_type(self) -> "StockMovementCreate":
        if self.quantity == 0:
            raise ValueError("Quantity cannot be zero")
        if self.movement_type != MovementType.COUNT_ADJ and self.quantity < 0:
            raise ValueError("Quantity must be positive for this movement type")
        return self


class StockMovementResponse(BaseModel):
    id: int
    part_id: int
    part_code: Optional[str] = None
    part_name: Optional[str] = None
    user_id: int
    user_full_name: Optional[str] = None
    order_id: Optional[int] = None
    movement_type: MovementType
    quantity: int
    movement_date: datetime
    note: Optional[str] = None
    created_date: datetime

    model_config = ConfigDict(from_attributes=True)