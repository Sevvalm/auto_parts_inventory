from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload
from backend.app.domain.models.part import Part
from backend.app.domain.models.part_compatibility import PartCompatibility
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.repositories.sqlalchemy.base_repo_impl import SQLAlchemyBaseRepository


class SQLAlchemyPartRepository(SQLAlchemyBaseRepository[Part], IPartRepository):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Part)

    def get_by_id(self, entity_id: int) -> Optional[Part]:
        stmt = (
            select(Part)
            .options(
                selectinload(Part.default_supplier),
                selectinload(
                    Part.compatibilities.and_(PartCompatibility.deleted_date.is_(None))
                ),
            )
            .where(Part.id == entity_id, Part.deleted_date.is_(None))
        )
        return self.db.scalars(stmt).first()

    def get_by_part_code(self, part_code: str) -> Optional[Part]:
        stmt = (
            select(Part)
            .options(
                selectinload(Part.default_supplier),
                selectinload(
                    Part.compatibilities.and_(PartCompatibility.deleted_date.is_(None))
                ),
            )
            .where(
                Part.part_code == part_code.strip(),
                Part.deleted_date.is_(None),
            )
        )
        return self.db.scalars(stmt).first()

    def get_all_active(self) -> List[Part]:
        stmt = (
            select(Part)
            .options(
                selectinload(Part.default_supplier),
                selectinload(
                    Part.compatibilities.and_(PartCompatibility.deleted_date.is_(None))
                ),
            )
            .where(Part.deleted_date.is_(None))
            .order_by(Part.name.asc())
        )
        return list(self.db.scalars(stmt).all())

    def search(
        self,
        query: Optional[str] = None,
        brand: Optional[str] = None,
        model: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Part]:
        stmt = (
            select(Part)
            .options(
                selectinload(Part.default_supplier),
                selectinload(
                    Part.compatibilities.and_(PartCompatibility.deleted_date.is_(None))
                ),
            )
            .where(Part.deleted_date.is_(None))
        )

        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(
                or_(
                    Part.part_code.ilike(pattern),
                    Part.name.ilike(pattern),
                    Part.oem_code.ilike(pattern),
                )
            )

        if brand or model:
            stmt = stmt.join(
                PartCompatibility,
                PartCompatibility.part_id == Part.id,
            ).where(PartCompatibility.deleted_date.is_(None))

            if brand:
                stmt = stmt.where(PartCompatibility.brand.ilike(f"%{brand.strip()}%"))
            if model:
                stmt = stmt.where(PartCompatibility.model.ilike(f"%{model.strip()}%"))

            stmt = stmt.distinct()

        stmt = stmt.order_by(Part.name.asc()).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())

    def add_compatibility(
        self,
        compatibility: PartCompatibility,
        commit: bool = True,
    ) -> PartCompatibility:
        self.db.add(compatibility)
        if commit:
            self.db.commit()
            self.db.refresh(compatibility)
        else:
            self.db.flush()
        return compatibility

    def get_compatibility_by_id(
        self,
        compatibility_id: int,
    ) -> Optional[PartCompatibility]:
        stmt = select(PartCompatibility).where(
            PartCompatibility.id == compatibility_id,
            PartCompatibility.deleted_date.is_(None),
        )
        return self.db.scalars(stmt).first()

    def remove_compatibility(
        self,
        compatibility: PartCompatibility,
        commit: bool = True,
    ) -> None:
        compatibility.deleted_date = datetime.now(timezone.utc)
        self.db.add(compatibility)
        if commit:
            self.db.commit()
        else:
            self.db.flush()