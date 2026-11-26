from backend.app.repositories.irepositories.base_repo import IBaseRepository
from backend.app.repositories.irepositories.movement_repo import IMovementRepository
from backend.app.repositories.irepositories.order_repo import IOrderRepository
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.repositories.irepositories.user_repo import IUserRepository

__all__ = [
    "IBaseRepository",
    "IUserRepository",
    "ISupplierRepository",
    "IPartRepository",
    "IOrderRepository",
    "IMovementRepository",
]