from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

import backend.app.domain.models
from backend.app.api.routes import (
    analytics_router,
    auth_router,
    movements_router,
    orders_router,
    parts_router,
    suppliers_router,
    users_router,
)
from backend.app.core.config import settings
from backend.app.core.database import Base, db_manager
from backend.app.seed import seed_database
from backend.app.services.exceptions import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=db_manager.engine)
    seed_database()
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    formatted_errors = []
    for err in exc.errors():
        loc = [str(part) for part in err.get("loc", []) if part != "body"]
        field_label = ".".join(loc)
        raw_msg = str(err.get("msg", "Validation error"))
        if raw_msg.startswith("Value error, "):
            raw_msg = raw_msg[len("Value error, "):]
        message = f"{field_label}: {raw_msg}" if field_label else raw_msg
        formatted_errors.append(
            {
                "type": err.get("type", "value_error"),
                "loc": list(err.get("loc", [])),
                "msg": message,
            }
        )
    return JSONResponse(
        status_code=422,
        content={"detail": formatted_errors},
    )


@app.get("/", tags=["System"])
def root():
    return {
        "message": "Automotive Spare Parts Inventory API is running",
        "docs": "/docs",
    }


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}


app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(suppliers_router, prefix="/api")
app.include_router(parts_router, prefix="/api")
app.include_router(movements_router, prefix="/api")
app.include_router(orders_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")