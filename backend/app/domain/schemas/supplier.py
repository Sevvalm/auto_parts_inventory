from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.domain.schemas.validators import (
    CleanStr,
    OptionalCleanStr,
    OptionalNullableEmailStr,
    ensure_fields_provided,
)


class SupplierBase(BaseModel):
    name: CleanStr = Field(min_length=1, max_length=150)
    phone: OptionalCleanStr = Field(default=None, max_length=30)
    email: OptionalNullableEmailStr = Field(default=None, max_length=150)
    avg_lead_time_days: int = Field(default=3, ge=1, le=365)


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    name: Optional[CleanStr] = Field(default=None, min_length=1, max_length=150)
    phone: OptionalCleanStr = Field(default=None, max_length=30)
    email: OptionalNullableEmailStr = Field(default=None, max_length=150)
    avg_lead_time_days: Optional[int] = Field(default=None, ge=1, le=365)

    @model_validator(mode="after")
    def validate_update_payload(self) -> "SupplierUpdate":
        ensure_fields_provided(self)
        for field_name in ("name", "avg_lead_time_days"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")
        return self


class SupplierResponse(SupplierBase):
    id: int
    created_date: datetime
    updated_date: datetime

    model_config = ConfigDict(from_attributes=True)