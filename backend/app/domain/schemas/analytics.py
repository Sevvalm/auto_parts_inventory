from decimal import Decimal
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel
from backend.app.domain.models.enums import ABCClass


class AlertAction(str, Enum):
    URGENT_ORDER = "URGENT_ORDER"
    NORMAL_ORDER = "NORMAL_ORDER"
    ORDER_PENDING = "ORDER_PENDING"
    NO_ACTION = "NO_ACTION"


class ABCAnalysisMethod(str, Enum):
    VALUE_BASED = "VALUE_BASED"
    FREQUENCY_BASED = "FREQUENCY_BASED"


class StockAlertResponse(BaseModel):
    part_id: int
    part_code: str
    part_name: str
    current_stock: int
    reorder_point: int
    abc_class: Optional[ABCClass] = None
    has_open_order: bool
    action: AlertAction
    message: str
    default_supplier_id: Optional[int] = None


class ABCPartResult(BaseModel):
    part_id: int
    part_code: str
    part_name: str
    current_stock: int
    total_usage_quantity: int
    unit_cost: Decimal
    annual_usage_value: Decimal
    share_percentage: float
    cumulative_percentage: float
    stock_turnover_rate: float
    abc_class: ABCClass


class ABCAnalysisResponse(BaseModel):
    method: ABCAnalysisMethod
    total_usage_value: Decimal
    items: List[ABCPartResult]


class DeadStockItemResponse(BaseModel):
    part_id: int
    part_code: str
    part_name: str
    current_stock: int
    purchase_price: Decimal
    tied_capital: Decimal
    days_since_last_movement: Optional[int] = None
    shelf_location: Optional[str] = None


class DashboardSummaryResponse(BaseModel):
    total_parts: int
    total_stock_value: Decimal
    urgent_alerts_count: int
    normal_alerts_count: int
    open_orders_count: int
    dead_stock_count: int