from typing import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.core.security import decode_access_token
from backend.app.domain.models.enums import UserRole
from backend.app.domain.models.user import User
from backend.app.repositories.sqlalchemy import (
    SQLAlchemyMovementRepository,
    SQLAlchemyOrderRepository,
    SQLAlchemyPartRepository,
    SQLAlchemySupplierRepository,
    SQLAlchemyUserRepository,
)
from backend.app.services import (
    AnalyticsService,
    AuthService,
    MovementService,
    OrderService,
    PartService,
    SupplierService,
    UserService,
)

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SQLAlchemyUserRepository(db))


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(SQLAlchemyUserRepository(db))


def get_supplier_service(db: Session = Depends(get_db)) -> SupplierService:
    return SupplierService(SQLAlchemySupplierRepository(db))


def get_part_service(db: Session = Depends(get_db)) -> PartService:
    return PartService(
        SQLAlchemyPartRepository(db),
        SQLAlchemySupplierRepository(db),
    )


def get_movement_service(db: Session = Depends(get_db)) -> MovementService:
    return MovementService(
        SQLAlchemyMovementRepository(db),
        SQLAlchemyPartRepository(db),
        SQLAlchemyOrderRepository(db),
    )


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(
        SQLAlchemyOrderRepository(db),
        SQLAlchemySupplierRepository(db),
        SQLAlchemyPartRepository(db),
        SQLAlchemyMovementRepository(db),
    )


def get_analytics_service(db: Session = Depends(get_db)) -> AnalyticsService:
    return AnalyticsService(
        SQLAlchemyPartRepository(db),
        SQLAlchemyOrderRepository(db),
        SQLAlchemyMovementRepository(db),
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided",
        )

    payload = decode_access_token(credentials.credentials)
    if payload is None or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    try:
        user_id = int(payload["sub"])
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
        )

    user_repo = SQLAlchemyUserRepository(db)
    user = user_repo.get_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or deactivated",
        )

    return user


def require_roles(*allowed_roles: UserRole) -> Callable[[User], User]:
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this operation",
            )
        return current_user

    return role_checker