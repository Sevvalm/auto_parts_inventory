from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from backend.app.api.dependencies import get_order_service, require_roles
from backend.app.domain.models.enums import OrderStatus, UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.order import (
    OrderCreate,
    OrderReceiveRequest,
    OrderResponse,
)
from backend.app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("", response_model=List[OrderResponse])
def list_orders(
    order_status: Optional[OrderStatus] = Query(default=None, alias="status"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.list_orders(status=order_status, skip=skip, limit=limit)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.get_order(order_id)


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    data: OrderCreate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.create_order(data, current_user.id)


@router.post("/{order_id}/place", response_model=OrderResponse)
def place_order(
    order_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.place_order(order_id, current_user.id)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.cancel_order(order_id)


@router.post("/{order_id}/receive", response_model=OrderResponse)
def receive_order(
    order_id: int,
    data: OrderReceiveRequest,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    order_service: OrderService = Depends(get_order_service),
):
    return order_service.receive_order(order_id, data, current_user.id)