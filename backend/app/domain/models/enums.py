from enum import Enum


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    WAREHOUSE_MANAGER = "WAREHOUSE_MANAGER"
    SERVICE_ADVISOR = "SERVICE_ADVISOR"


class ABCClass(str, Enum):
    A = "A"
    B = "B"
    C = "C"


class OrderStatus(str, Enum):
    DRAFT = "DRAFT"
    PLACED = "PLACED"
    PARTIALLY_DELIVERED = "PARTIALLY_DELIVERED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class MovementType(str, Enum):
    IN = "IN"
    SERVICE_USE = "SERVICE_USE"
    SALE = "SALE"
    RETURN = "RETURN"
    COUNT_ADJ = "COUNT_ADJ"