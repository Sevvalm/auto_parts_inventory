from typing import List, Optional
from backend.app.domain.models.supplier import Supplier
from backend.app.domain.schemas.supplier import SupplierCreate, SupplierUpdate
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.services.exceptions import BadRequestError, NotFoundError


class SupplierService:
    def __init__(self, supplier_repo: ISupplierRepository) -> None:
        self.supplier_repo = supplier_repo

    def list_suppliers(
        self,
        query: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Supplier]:
        return self.supplier_repo.search(query=query, skip=skip, limit=limit)

    def get_supplier(self, supplier_id: int) -> Supplier:
        supplier = self.supplier_repo.get_by_id(supplier_id)
        if supplier is None:
            raise NotFoundError("Supplier not found")
        return supplier

    def create_supplier(self, data: SupplierCreate) -> Supplier:
        name = data.name.strip()
        if not name:
            raise BadRequestError("Supplier name cannot be empty")

        supplier = Supplier(
            name=name,
            phone=data.phone.strip() if data.phone and data.phone.strip() else None,
            email=data.email.strip().lower() if data.email and data.email.strip() else None,
            avg_lead_time_days=data.avg_lead_time_days,
        )
        return self.supplier_repo.create(supplier)

    def update_supplier(self, supplier_id: int, data: SupplierUpdate) -> Supplier:
        supplier = self.get_supplier(supplier_id)

        if "name" in data.model_fields_set:
            if data.name is None or not data.name.strip():
                raise BadRequestError("Supplier name cannot be empty")
            supplier.name = data.name.strip()

        if "phone" in data.model_fields_set:
            supplier.phone = (
                data.phone.strip() if data.phone and data.phone.strip() else None
            )

        if "email" in data.model_fields_set:
            supplier.email = (
                data.email.strip().lower() if data.email and data.email.strip() else None
            )

        if "avg_lead_time_days" in data.model_fields_set:
            if data.avg_lead_time_days is None:
                raise BadRequestError("Average lead time cannot be null")
            supplier.avg_lead_time_days = data.avg_lead_time_days

        return self.supplier_repo.update(supplier)

    def delete_supplier(self, supplier_id: int) -> None:
        supplier = self.get_supplier(supplier_id)
        self.supplier_repo.soft_delete(supplier)