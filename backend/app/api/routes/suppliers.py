from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status

from backend.app.api.dependencies import get_supplier_service, require_roles
from backend.app.domain.models.enums import UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.supplier import (
    SupplierCreate,
    SupplierResponse,
    SupplierUpdate,
)
from backend.app.services.supplier_service import SupplierService

router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


@router.get("", response_model=List[SupplierResponse])
def list_suppliers(
    query: Optional[str] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    supplier_service: SupplierService = Depends(get_supplier_service),
):
    return supplier_service.list_suppliers(query=query, skip=skip, limit=limit)


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(
    supplier_id: int,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    supplier_service: SupplierService = Depends(get_supplier_service),
):
    return supplier_service.get_supplier(supplier_id)


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(
    data: SupplierCreate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    supplier_service: SupplierService = Depends(get_supplier_service),
):
    return supplier_service.create_supplier(data)


@router.put("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    data: SupplierUpdate,
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    supplier_service: SupplierService = Depends(get_supplier_service),
):
    return supplier_service.update_supplier(supplier_id, data)


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(
    supplier_id: int,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    supplier_service: SupplierService = Depends(get_supplier_service),
):
    supplier_service.delete_supplier(supplier_id)