from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from backend.app.api.dependencies import get_movement_service, require_roles
from backend.app.domain.models.enums import MovementType, UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.stock_movement import (
    StockMovementCreate,
    StockMovementResponse,
)
from backend.app.services.movement_service import MovementService

router = APIRouter(prefix="/movements", tags=["Stock Movements"])


@router.get("", response_model=List[StockMovementResponse])
def list_movements(
    part_id: Optional[int] = Query(default=None, gt=0),
    movement_type: Optional[MovementType] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.WAREHOUSE_MANAGER,
            UserRole.SERVICE_ADVISOR,
        )
    ),
    movement_service: MovementService = Depends(get_movement_service),
):
    return movement_service.list_movements(
        part_id=part_id,
        movement_type=movement_type,
        skip=skip,
        limit=limit,
    )


@router.post(
    "",
    response_model=StockMovementResponse,
    status_code=status.HTTP_201_CREATED,
)
def record_movement(
    data: StockMovementCreate,
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.WAREHOUSE_MANAGER,
            UserRole.SERVICE_ADVISOR,
        )
    ),
    movement_service: MovementService = Depends(get_movement_service),
):
    if (
        current_user.role == UserRole.SERVICE_ADVISOR
        and data.movement_type in (MovementType.IN, MovementType.COUNT_ADJ)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Service advisors cannot record stock receipts or count adjustments",
        )

    return movement_service.record_movement(data, current_user.id)