from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from typing import List
from backend.app.domain.models.enums import ABCClass
from backend.app.domain.schemas.analytics import ABCPartResult


@dataclass
class PartUsageInput:
    part_id: int
    part_code: str
    part_name: str
    unit_cost: Decimal
    total_quantity: int
    movement_count: int
    current_stock: int = 0


class IABCStrategy(ABC):
    @abstractmethod
    def classify(self, usage_items: List[PartUsageInput]) -> List[ABCPartResult]:
        pass


class ValueBasedABCStrategy(IABCStrategy):
    def classify(self, usage_items: List[PartUsageInput]) -> List[ABCPartResult]:
        enriched = []
        for item in usage_items:
            annual_value = item.unit_cost * Decimal(item.total_quantity)
            enriched.append((item, annual_value))

        enriched.sort(key=lambda pair: pair[1], reverse=True)
        total_value = sum((pair[1] for pair in enriched), Decimal("0.00"))

        results: List[ABCPartResult] = []
        cumulative_pct = 0.0

        for item, annual_value in enriched:
            if total_value > 0 and annual_value > 0:
                share_pct = float((annual_value / total_value) * Decimal("100"))
                if cumulative_pct < 80.0:
                    abc_class = ABCClass.A
                elif cumulative_pct < 95.0:
                    abc_class = ABCClass.B
                else:
                    abc_class = ABCClass.C
                cumulative_pct = min(100.0, cumulative_pct + share_pct)
            else:
                share_pct = 0.0
                abc_class = ABCClass.C

            turnover_rate = round(
                item.total_quantity / max(item.current_stock, 1),
                2,
            )

            results.append(
                ABCPartResult(
                    part_id=item.part_id,
                    part_code=item.part_code,
                    part_name=item.part_name,
                    current_stock=item.current_stock,
                    total_usage_quantity=item.total_quantity,
                    unit_cost=item.unit_cost,
                    annual_usage_value=annual_value.quantize(Decimal("0.01")),
                    share_percentage=round(share_pct, 2),
                    cumulative_percentage=round(cumulative_pct, 2),
                    stock_turnover_rate=turnover_rate,
                    abc_class=abc_class,
                )
            )

        return results


class FrequencyBasedABCStrategy(IABCStrategy):
    def classify(self, usage_items: List[PartUsageInput]) -> List[ABCPartResult]:
        sorted_items = sorted(
            usage_items,
            key=lambda item: item.total_quantity,
            reverse=True,
        )
        total_qty = sum(item.total_quantity for item in sorted_items)

        results: List[ABCPartResult] = []
        cumulative_pct = 0.0

        for item in sorted_items:
            annual_value = item.unit_cost * Decimal(item.total_quantity)
            if total_qty > 0 and item.total_quantity > 0:
                share_pct = (item.total_quantity / total_qty) * 100.0
                if cumulative_pct < 80.0:
                    abc_class = ABCClass.A
                elif cumulative_pct < 95.0:
                    abc_class = ABCClass.B
                else:
                    abc_class = ABCClass.C
                cumulative_pct = min(100.0, cumulative_pct + share_pct)
            else:
                share_pct = 0.0
                abc_class = ABCClass.C

            turnover_rate = round(
                item.total_quantity / max(item.current_stock, 1),
                2,
            )

            results.append(
                ABCPartResult(
                    part_id=item.part_id,
                    part_code=item.part_code,
                    part_name=item.part_name,
                    current_stock=item.current_stock,
                    total_usage_quantity=item.total_quantity,
                    unit_cost=item.unit_cost,
                    annual_usage_value=annual_value.quantize(Decimal("0.01")),
                    share_percentage=round(share_pct, 2),
                    cumulative_percentage=round(cumulative_pct, 2),
                    stock_turnover_rate=turnover_rate,
                    abc_class=abc_class,
                )
            )

        return results