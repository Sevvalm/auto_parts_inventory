from datetime import datetime, timezone
from typing import List, Optional, Set
from backend.app.domain.models.enums import MovementType, OrderStatus
from backend.app.domain.models.order import Order, OrderItem
from backend.app.domain.models.stock_movement import StockMovement
from backend.app.domain.schemas.order import OrderCreate, OrderReceiveRequest
from backend.app.repositories.irepositories.movement_repo import IMovementRepository
from backend.app.repositories.irepositories.order_repo import IOrderRepository
from backend.app.repositories.irepositories.part_repo import IPartRepository
from backend.app.repositories.irepositories.supplier_repo import ISupplierRepository
from backend.app.services.exceptions import BadRequestError, NotFoundError


class OrderService:
    def __init__(
        self,
        order_repo: IOrderRepository,
        supplier_repo: ISupplierRepository,
        part_repo: IPartRepository,
        movement_repo: IMovementRepository,
    ) -> None:
        self.order_repo = order_repo
        self.supplier_repo = supplier_repo
        self.part_repo = part_repo
        self.movement_repo = movement_repo

    def list_orders(
        self,
        status: Optional[OrderStatus] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Order]:
        return self.order_repo.get_all_with_items(
            status=status,
            skip=skip,
            limit=limit,
        )

    def get_order(self, order_id: int) -> Order:
        order = self.order_repo.get_by_id_with_items(order_id)
        if order is None:
            raise NotFoundError("Order not found")
        return order

    def create_order(self, data: OrderCreate, user_id: int) -> Order:
        supplier = self.supplier_repo.get_by_id(data.supplier_id)
        if supplier is None:
            raise NotFoundError("Supplier not found")

        order = Order(
            supplier_id=supplier.id,
            created_by=user_id,
            status=OrderStatus.DRAFT,
        )

        seen_part_ids: Set[int] = set()
        for item_data in data.items:
            if item_data.part_id in seen_part_ids:
                raise BadRequestError(
                    f"Duplicate part_id {item_data.part_id} in order items"
                )
            seen_part_ids.add(item_data.part_id)

            part = self.part_repo.get_by_id(item_data.part_id)
            if part is None:
                raise NotFoundError(f"Part not found with id {item_data.part_id}")

            unit_price = (
                item_data.unit_price
                if item_data.unit_price is not None
                else part.purchase_price
            )
            order.items.append(
                OrderItem(
                    part_id=part.id,
                    quantity=item_data.quantity,
                    received_quantity=0,
                    unit_price=unit_price,
                )
            )

        created = self.order_repo.create(order)
        return self.get_order(created.id)

    def place_order(self, order_id: int, admin_id: int) -> Order:
        order = self.get_order(order_id)
        if order.status != OrderStatus.DRAFT:
            raise BadRequestError("Only draft orders can be placed")

        order.status = OrderStatus.PLACED
        order.approved_by = admin_id
        order.order_date = datetime.now(timezone.utc)
        self.order_repo.update(order)
        return self.get_order(order.id)

    def cancel_order(self, order_id: int) -> Order:
        order = self.get_order(order_id)
        if order.status not in (OrderStatus.DRAFT, OrderStatus.PLACED):
            raise BadRequestError("Only draft or placed orders can be cancelled")

        order.status = OrderStatus.CANCELLED
        self.order_repo.update(order)
        return self.get_order(order.id)

    def receive_order(
        self,
        order_id: int,
        data: OrderReceiveRequest,
        user_id: int,
    ) -> Order:
        order = self.get_order(order_id)
        if order.status not in (
            OrderStatus.PLACED,
            OrderStatus.PARTIALLY_DELIVERED,
        ):
            raise BadRequestError(
                "Order must be placed or partially delivered to receive items"
            )

        item_map = {item.id: item for item in order.items}
        now = datetime.now(timezone.utc)

        for recv in data.items:
            order_item = item_map.get(recv.order_item_id)
            if order_item is None:
                raise NotFoundError(
                    f"Order item {recv.order_item_id} does not belong to this order"
                )

            new_received = order_item.received_quantity + recv.received_quantity
            if new_received > order_item.quantity:
                raise BadRequestError(
                    f"Received quantity exceeds ordered quantity for item {order_item.id}"
                )

            part = self.part_repo.get_by_id(order_item.part_id)
            if part is None:
                raise NotFoundError(f"Part {order_item.part_id} not found")

            order_item.received_quantity = new_received
            part.current_stock += recv.received_quantity
            self.part_repo.update(part, commit=False)

            movement = StockMovement(
                part_id=part.id,
                user_id=user_id,
                order_id=order.id,
                movement_type=MovementType.IN,
                quantity=recv.received_quantity,
                movement_date=now,
                note=f"Order #{order.id} delivery receipt",
            )
            self.movement_repo.create(movement, commit=False)

        all_delivered = all(
            item.received_quantity == item.quantity for item in order.items
        )
        order.status = (
            OrderStatus.DELIVERED
            if all_delivered
            else OrderStatus.PARTIALLY_DELIVERED
        )

        self.order_repo.update(order, commit=True)
        return self.get_order(order.id)