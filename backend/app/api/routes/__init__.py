from backend.app.api.routes.analytics import router as analytics_router
from backend.app.api.routes.auth import router as auth_router
from backend.app.api.routes.movements import router as movements_router
from backend.app.api.routes.orders import router as orders_router
from backend.app.api.routes.parts import router as parts_router
from backend.app.api.routes.suppliers import router as suppliers_router
from backend.app.api.routes.users import router as users_router

__all__ = [
    "auth_router",
    "users_router",
    "suppliers_router",
    "parts_router",
    "movements_router",
    "orders_router",
    "analytics_router",
]