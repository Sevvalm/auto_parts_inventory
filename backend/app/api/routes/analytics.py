from typing import List

from fastapi import APIRouter, Depends, Query

from backend.app.api.dependencies import get_analytics_service, require_roles
from backend.app.domain.models.enums import UserRole
from backend.app.domain.models.user import User
from backend.app.domain.schemas.analytics import (
    ABCAnalysisMethod,
    ABCAnalysisResponse,
    DashboardSummaryResponse,
    DeadStockItemResponse,
    StockAlertResponse,
)
from backend.app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics & Alerts"])


@router.get("/dashboard", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    return analytics_service.get_dashboard_summary()


@router.get("/alerts", response_model=List[StockAlertResponse])
def get_stock_alerts(
    include_no_action: bool = Query(default=False),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN, UserRole.WAREHOUSE_MANAGER)
    ),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    return analytics_service.get_stock_alerts(include_no_action=include_no_action)


@router.post("/abc", response_model=ABCAnalysisResponse)
def run_abc_analysis(
    method: ABCAnalysisMethod = Query(default=ABCAnalysisMethod.VALUE_BASED),
    days: int = Query(default=365, ge=1, le=3650),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    return analytics_service.run_abc_analysis(method=method, days=days)


@router.get("/dead-stock", response_model=List[DeadStockItemResponse])
def get_dead_stock(
    inactive_days: int = Query(default=60, ge=1, le=3650),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
    analytics_service: AnalyticsService = Depends(get_analytics_service),
):
    return analytics_service.get_dead_stock(inactive_days=inactive_days)