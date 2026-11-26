from typing import List, Optional
from backend.app.domain.models.supplier import Supplier
from backend.app.domain.schemas.supplier import SupplierCreate, SupplierUpdate
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.services.exceptions import NotFoundError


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
        supplier = Supplier(
            name=data.name.strip(),
            phone=data.phone.strip() if data.phone else None,
            email=data.email,
            avg_lead_time_days=data.avg_lead_time_days,
        )
        return self.supplier_repo.create(supplier)

    def update_supplier(self, supplier_id: int, data: SupplierUpdate) -> Supplier:
        supplier = self.get_supplier(supplier_id)

        if data.name is not None:
            supplier.name = data.name.strip()
        if data.phone is not None:
            supplier.phone = data.phone.strip() if data.phone else None
        if data.email is not None:
            supplier.email = data.email
        if data.avg_lead_time_days is not None:
            supplier.avg_lead_time_days = data.avg_lead_time_days

        return self.supplier_repo.update(supplier)

    def delete_supplier(self, supplier_id: int) -> None:
        supplier = self.get_supplier(supplier_id)
        self.supplier_repo.soft_delete(supplier)