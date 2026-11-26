from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from backend.app.api.dependencies import get_part_service, require_roles
from backend.app.domain.models.enums import UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.part import (
    PartCompatibilityCreate,
    PartCompatibilityResponse,
    PartCreate,
    PartResponse,
    PartUpdate,
)
from backend.app.services.part_service import PartService

router = APIRouter(prefix="/parts", tags=["Parts"])


@router.get("", response_model=List[PartResponse])
def search_parts(
    query: Optional[str] = Query(default=None),
    brand: Optional[str] = Query(default=None),
    model: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.WAREHOUSE_MANAGER,
            UserRole.SERVICE_ADVISOR,
        )
    ),
    part_service: PartService = Depends(get_part_service),
):
    return part_service.search_parts(
        query=query,
        brand=brand,
        model=model,
        skip=skip,
        limit=limit,
    )


@router.get("/{part_id}", response_model=PartResponse)
def get_part(
    part_id: int,
    current_user: User = Depends(
        require_roles(
            UserRole.ADMIN,
            UserRole.WAREHOUSE_MANAGER,
            UserRole.SERVICE_ADVISOR,
        )
    ),
    part_service: PartService = Depends(get_part_service),
):
    return part_service.get_part(part_id)


@router.post("", response_model=PartResponse, status_code=status.HTTP_201_CREATED)
def create_part(
    data: PartCreate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    part_service: PartService = Depends(get_part_service),
):
    return part_service.create_part(data)


@router.put("/{part_id}", response_model=PartResponse)
def update_part(
    part_id: int,
    data: PartUpdate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    part_service: PartService = Depends(get_part_service),
):
    return part_service.update_part(part_id, data)


@router.delete("/{part_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_part(
    part_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    part_service: PartService = Depends(get_part_service),
):
    part_service.delete_part(part_id)


@router.post(
    "/{part_id}/compatibilities",
    response_model=PartCompatibilityResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_compatibility(
    part_id: int,
    data: PartCompatibilityCreate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    part_service: PartService = Depends(get_part_service),
):
    return part_service.add_compatibility(part_id, data)


@router.delete(
    "/{part_id}/compatibilities/{compatibility_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_compatibility(
    part_id: int,
    compatibility_id: int,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    part_service: PartService = Depends(get_part_service),
):
    part_service.remove_compatibility(part_id, compatibility_id)