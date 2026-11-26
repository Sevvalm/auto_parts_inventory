from typing import List, Optional
from backend.app.domain.models.part import Part
from backend.app.domain.models.part_compatibility import PartCompatibility
from backend.app.domain.schemas.part import (
    PartCompatibilityCreate,
    PartCreate,
    PartUpdate,
)
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.services.exceptions import ConflictError, NotFoundError


class PartService:
    def __init__(
        self,
        part_repo: IPartRepository,
        supplier_repo: ISupplierRepository,
    ) -> None:
        self.part_repo = part_repo
        self.supplier_repo = supplier_repo

    def search_parts(
        self,
        query: Optional[str] = None,
        brand: Optional[str] = None,
        model: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Part]:
        return self.part_repo.search(
            query=query,
            brand=brand,
            model=model,
            skip=skip,
            limit=limit,
        )

    def get_part(self, part_id: int) -> Part:
        part = self.part_repo.get_by_id(part_id)
        if part is None:
            raise NotFoundError("Part not found")
        return part

    def create_part(self, data: PartCreate) -> Part:
        existing = self.part_repo.get_by_part_code(data.part_code)
        if existing is not None:
            raise ConflictError("Part code already exists")

        if data.default_supplier_id is not None:
            supplier = self.supplier_repo.get_by_id(data.default_supplier_id)
            if supplier is None:
                raise NotFoundError("Default supplier not found")

        part = Part(
            part_code=data.part_code.strip(),
            name=data.name.strip(),
            oem_code=data.oem_code.strip() if data.oem_code and data.oem_code.strip() else None,
            unit=data.unit.strip(),
            min_stock=data.min_stock,
            reorder_point=data.reorder_point,
            current_stock=data.current_stock,
            purchase_price=data.purchase_price,
            sale_price=data.sale_price,
            shelf_location=(
                data.shelf_location.strip()
                if data.shelf_location and data.shelf_location.strip()
                else None
            ),
            default_supplier_id=data.default_supplier_id,
        )

        for comp_data in data.compatibilities:
            part.compatibilities.append(
                PartCompatibility(
                    brand=comp_data.brand.strip(),
                    model=comp_data.model.strip(),
                    year_range=(
                        comp_data.year_range.strip()
                        if comp_data.year_range and comp_data.year_range.strip()
                        else None
                    ),
                )
            )

        created = self.part_repo.create(part)
        return self.get_part(created.id)

    def update_part(self, part_id: int, data: PartUpdate) -> Part:
        part = self.get_part(part_id)

        if data.part_code is not None and data.part_code.strip() != part.part_code:
            existing = self.part_repo.get_by_part_code(data.part_code)
            if existing is not None:
                raise ConflictError("Part code already exists")
            part.part_code = data.part_code.strip()

        if "default_supplier_id" in data.model_fields_set:
            if data.default_supplier_id is None:
                part.default_supplier_id = None
            else:
                supplier = self.supplier_repo.get_by_id(data.default_supplier_id)
                if supplier is None:
                    raise NotFoundError("Default supplier not found")
                part.default_supplier_id = data.default_supplier_id

        if data.name is not None:
            part.name = data.name.strip()
        if "oem_code" in data.model_fields_set:
            part.oem_code = (
                data.oem_code.strip()
                if data.oem_code and data.oem_code.strip()
                else None
            )
        if data.unit is not None:
            part.unit = data.unit.strip()
        if data.min_stock is not None:
            part.min_stock = data.min_stock
        if data.reorder_point is not None:
            part.reorder_point = data.reorder_point
        if data.purchase_price is not None:
            part.purchase_price = data.purchase_price
        if data.sale_price is not None:
            part.sale_price = data.sale_price
        if "shelf_location" in data.model_fields_set:
            part.shelf_location = (
                data.shelf_location.strip()
                if data.shelf_location and data.shelf_location.strip()
                else None
            )

        updated = self.part_repo.update(part)
        return self.get_part(updated.id)

    def delete_part(self, part_id: int) -> None:
        part = self.get_part(part_id)
        self.part_repo.soft_delete(part)

    def add_compatibility(
        self,
        part_id: int,
        data: PartCompatibilityCreate,
    ) -> PartCompatibility:
        self.get_part(part_id)
        compatibility = PartCompatibility(
            part_id=part_id,
            brand=data.brand.strip(),
            model=data.model.strip(),
            year_range=(
                data.year_range.strip()
                if data.year_range and data.year_range.strip()
                else None
            ),
        )
        return self.part_repo.add_compatibility(compatibility)

    def remove_compatibility(self, part_id: int, compatibility_id: int) -> None:
        self.get_part(part_id)
        compatibility = self.part_repo.get_compatibility_by_id(compatibility_id)
        if compatibility is None or compatibility.part_id != part_id:
            raise NotFoundError("Part compatibility record not found")
        self.part_repo.remove_compatibility(compatibility)