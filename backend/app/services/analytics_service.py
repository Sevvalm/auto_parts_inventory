from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Dict, List
from backend.app.domain.models.enums import ABCClass
from backend.app.domain.schemas.analytics import (
    ABCAnalysisMethod,
    ABCAnalysisResponse,
    AlertAction,
    DashboardSummaryResponse,
    DeadStockItemResponse,
    StockAlertResponse,
)
from backend.app.repositories.irepositories.movement_repo import IMovementRepository
from backend.app.repositories.irepositories.order_repo import IOrderRepository
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.services.strategies.abc_strategy import (
    FrequencyBasedABCStrategy,
    IABCStrategy,
    PartUsageInput,
    ValueBasedABCStrategy,
)


class AnalyticsService:
    def __init__(
        self,
        part_repo: IPartRepository,
        order_repo: IOrderRepository,
        movement_repo: IMovementRepository,
    ) -> None:
        self.part_repo = part_repo
        self.order_repo = order_repo
        self.movement_repo = movement_repo

    def _select_abc_strategy(self, method: ABCAnalysisMethod) -> IABCStrategy:
        if method == ABCAnalysisMethod.FREQUENCY_BASED:
            return FrequencyBasedABCStrategy()
        return ValueBasedABCStrategy()

    def _normalize_datetime(self, value: object) -> datetime:
        if isinstance(value, str):
            parsed = datetime.fromisoformat(value)
        elif isinstance(value, datetime):
            parsed = value
        else:
            parsed = datetime.now(timezone.utc)

        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed

    def get_stock_alerts(
        self,
        include_no_action: bool = False,
    ) -> List[StockAlertResponse]:
        parts = self.part_repo.get_all_active()
        open_order_part_ids = self.order_repo.get_open_order_part_ids()
        alerts: List[StockAlertResponse] = []

        for part in parts:
            is_low = part.current_stock <= part.reorder_point
            has_open_order = part.id in open_order_part_ids
            is_critical = part.abc_class == ABCClass.A

            if not is_low:
                action = AlertAction.NO_ACTION
                message = "Stock level is sufficient"
            elif has_open_order:
                action = AlertAction.ORDER_PENDING
                message = "Low stock, open order is pending delivery"
            elif is_critical:
                action = AlertAction.URGENT_ORDER
                message = "Urgent order recommended for Class A critical part"
            else:
                action = AlertAction.NORMAL_ORDER
                message = "Normal reorder recommended"

            if include_no_action or action != AlertAction.NO_ACTION:
                alerts.append(
                    StockAlertResponse(
                        part_id=part.id,
                        part_code=part.part_code,
                        part_name=part.name,
                        current_stock=part.current_stock,
                        reorder_point=part.reorder_point,
                        abc_class=part.abc_class,
                        has_open_order=has_open_order,
                        action=action,
                        message=message,
                        default_supplier_id=part.default_supplier_id,
                    )
                )

        priority = {
            AlertAction.URGENT_ORDER: 0,
            AlertAction.NORMAL_ORDER: 1,
            AlertAction.ORDER_PENDING: 2,
            AlertAction.NO_ACTION: 3,
        }
        alerts.sort(key=lambda a: (priority[a.action], a.current_stock))
        return alerts

    def run_abc_analysis(
        self,
        method: ABCAnalysisMethod = ABCAnalysisMethod.VALUE_BASED,
        days: int = 365,
    ) -> ABCAnalysisResponse:
        parts = self.part_repo.get_all_active()
        since_date = datetime.now(timezone.utc) - timedelta(days=days)
        movements = self.movement_repo.get_outgoing_since(since_date)

        qty_by_part: Dict[int, int] = {}
        count_by_part: Dict[int, int] = {}
        for mov in movements:
            qty_by_part[mov.part_id] = qty_by_part.get(mov.part_id, 0) + mov.quantity
            count_by_part[mov.part_id] = count_by_part.get(mov.part_id, 0) + 1

        usage_inputs: List[PartUsageInput] = [
            PartUsageInput(
                part_id=part.id,
                part_code=part.part_code,
                part_name=part.name,
                unit_cost=part.purchase_price,
                total_quantity=qty_by_part.get(part.id, 0),
                movement_count=count_by_part.get(part.id, 0),
                current_stock=part.current_stock,
            )
            for part in parts
        ]

        strategy = self._select_abc_strategy(method)
        results = strategy.classify(usage_inputs)

        updated = False
        part_map = {part.id: part for part in parts}
        for res in results:
            part = part_map.get(res.part_id)
            if part is not None and part.abc_class != res.abc_class:
                part.abc_class = res.abc_class
                self.part_repo.update(part, commit=False)
                updated = True

        if updated:
            self.part_repo.commit()

        total_usage_value = sum(
            (res.annual_usage_value for res in results),
            Decimal("0.00"),
        )

        return ABCAnalysisResponse(
            method=method,
            total_usage_value=total_usage_value.quantize(Decimal("0.01")),
            items=results,
        )

    def get_dead_stock(
        self,
        inactive_days: int = 60,
    ) -> List[DeadStockItemResponse]:
        parts = self.part_repo.get_all_active()
        last_dates = self.movement_repo.get_last_outgoing_dates()
        now = datetime.now(timezone.utc)
        dead_items: List[DeadStockItemResponse] = []

        for part in parts:
            if part.current_stock <= 0:
                continue

            last_raw = last_dates.get(part.id)
            if last_raw is None:
                created_dt = self._normalize_datetime(part.created_date)
                days_since = None
                is_dead = (now - created_dt).days >= inactive_days
            else:
                last_dt = self._normalize_datetime(last_raw)
                days_since = (now - last_dt).days
                is_dead = days_since >= inactive_days

            if is_dead:
                tied_capital = (
                    Decimal(part.current_stock) * part.purchase_price
                ).quantize(Decimal("0.01"))
                dead_items.append(
                    DeadStockItemResponse(
                        part_id=part.id,
                        part_code=part.part_code,
                        part_name=part.name,
                        current_stock=part.current_stock,
                        purchase_price=part.purchase_price,
                        tied_capital=tied_capital,
                        days_since_last_movement=days_since,
                        shelf_location=part.shelf_location,
                    )
                )

        dead_items.sort(key=lambda item: item.tied_capital, reverse=True)
        return dead_items

    def get_dashboard_summary(self) -> DashboardSummaryResponse:
        parts = self.part_repo.get_all_active()
        alerts = self.get_stock_alerts(include_no_action=False)
        dead_stock = self.get_dead_stock(inactive_days=60)
        open_orders_count = self.order_repo.count_open_orders()

        total_stock_value = sum(
            (Decimal(part.current_stock) * part.purchase_price for part in parts),
            Decimal("0.00"),
        ).quantize(Decimal("0.01"))

        urgent_count = sum(
            1 for a in alerts if a.action == AlertAction.URGENT_ORDER
        )
        normal_count = sum(
            1 for a in alerts if a.action == AlertAction.NORMAL_ORDER
        )

        return DashboardSummaryResponse(
            total_parts=len(parts),
            total_stock_value=total_stock_value,
            urgent_alerts_count=urgent_count,
            normal_alerts_count=normal_count,
            open_orders_count=open_orders_count,
            dead_stock_count=len(dead_stock),
        )