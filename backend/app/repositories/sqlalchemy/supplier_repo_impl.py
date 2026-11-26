from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.app.domain.models.supplier import Supplier
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.repositories.sqlalchemy.base_repo_impl import SQLAlchemyBaseRepository


class SQLAlchemySupplierRepository(
    SQLAlchemyBaseRepository[Supplier], ISupplierRepository
):
    def __init__(self, db: Session) -> None:
        super().__init__(db, Supplier)

    def search(
        self,
        query: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Supplier]:
        stmt = select(Supplier).where(Supplier.deleted_date.is_(None))
        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(Supplier.name.ilike(pattern))
        stmt = stmt.order_by(Supplier.name.asc()).offset(skip).limit(limit)
        return list(self.db.scalars(stmt).all())