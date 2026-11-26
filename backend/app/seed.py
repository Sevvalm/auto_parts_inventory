from datetime import datetime, timedelta, timezone
from decimal import Decimal

from backend.app.core.database import db_manager
from backend.app.core.security import hash_password
from backend.app.domain.models import (
    MovementType,
    Order,
    OrderItem,
    OrderStatus,
    Part,
    PartCompatibility,
    StockMovement,
    Supplier,
    User,
    UserRole,
)
from backend.app.domain.schemas.analytics import ABCAnalysisMethod
from backend.app.repositories.sqlalchemy import (
    SQLAlchemyMovementRepository,
    SQLAlchemyOrderRepository,
    SQLAlchemyPartRepository,
    SQLAlchemyUserRepository,
)
from backend.app.services.analytics_service import AnalyticsService


def seed_database() -> None:
    db = db_manager.get_session()
    try:
        user_repo = SQLAlchemyUserRepository(db)
        if user_repo.count_active() > 0:
            return

        admin = User(
            name="Alex",
            surname="Morgan",
            email="admin@autoservice.com",
            role=UserRole.ADMIN,
            password_hash=hash_password("Admin123!"),
        )
        warehouse_manager = User(
            name="Daniel",
            surname="Carter",
            email="warehouse@autoservice.com",
            role=UserRole.WAREHOUSE_MANAGER,
            password_hash=hash_password("Warehouse123!"),
        )
        service_advisor = User(
            name="Sam",
            surname="Miller",
            email="advisor@autoservice.com",
            role=UserRole.SERVICE_ADVISOR,
            password_hash=hash_password("Advisor123!"),
        )
        db.add_all([admin, warehouse_manager, service_advisor])
        db.flush()

        sup_bosphorus = Supplier(
            name="Bosphorus Auto Parts Co.",
            phone="+90 212 555 0101",
            email="sales@bosphorusparts.com",
            avg_lead_time_days=2,
        )
        sup_anatolia = Supplier(
            name="Anatolia OEM Supply Ltd.",
            phone="+90 216 555 0202",
            email="orders@anatoliaoem.com",
            avg_lead_time_days=4,
        )
        sup_euro = Supplier(
            name="EuroSpare Distribution",
            phone="+90 312 555 0303",
            email="info@eurospare.com",
            avg_lead_time_days=5,
        )
        db.add_all([sup_bosphorus, sup_anatolia, sup_euro])
        db.flush()

        part_oil = Part(
            part_code="OIL-5W30-4L",
            name="Engine Oil 5W-30 (4L)",
            oem_code="OEM-OIL-530",
            unit="Liter",
            min_stock=5,
            reorder_point=15,
            current_stock=6,
            purchase_price=Decimal("650.00"),
            sale_price=Decimal("920.00"),
            shelf_location="A-01",
            default_supplier_id=sup_bosphorus.id,
        )
        part_brake = Part(
            part_code="BRK-FR-001",
            name="Front Brake Pad Set",
            oem_code="OEM-41060",
            unit="Set",
            min_stock=4,
            reorder_point=10,
            current_stock=5,
            purchase_price=Decimal("800.00"),
            sale_price=Decimal("1250.00"),
            shelf_location="A-04",
            default_supplier_id=sup_anatolia.id,
        )
        part_clutch = Part(
            part_code="CLU-KIT-002",
            name="Clutch Kit",
            oem_code="OEM-30009",
            unit="Set",
            min_stock=2,
            reorder_point=4,
            current_stock=12,
            purchase_price=Decimal("4500.00"),
            sale_price=Decimal("6400.00"),
            shelf_location="B-02",
            default_supplier_id=sup_euro.id,
        )
        part_oil_filter = Part(
            part_code="FLT-OIL-003",
            name="Oil Filter",
            oem_code="OEM-15208",
            unit="Piece",
            min_stock=6,
            reorder_point=12,
            current_stock=8,
            purchase_price=Decimal("110.00"),
            sale_price=Decimal("220.00"),
            shelf_location="A-02",
            default_supplier_id=sup_bosphorus.id,
        )
        part_pollen = Part(
            part_code="FLT-POL-004",
            name="Cabin Pollen Filter",
            oem_code="OEM-27277",
            unit="Piece",
            min_stock=4,
            reorder_point=8,
            current_stock=18,
            purchase_price=Decimal("90.00"),
            sale_price=Decimal("190.00"),
            shelf_location="A-03",
            default_supplier_id=sup_bosphorus.id,
        )
        part_bulb = Part(
            part_code="BLB-H7-005",
            name="Headlight Bulb H7",
            oem_code="OEM-H755W",
            unit="Piece",
            min_stock=5,
            reorder_point=10,
            current_stock=35,
            purchase_price=Decimal("60.00"),
            sale_price=Decimal("140.00"),
            shelf_location="C-01",
            default_supplier_id=sup_anatolia.id,
        )
        part_wiper = Part(
            part_code="WIP-BLD-006",
            name="Wiper Blade Set",
            oem_code="OEM-28890",
            unit="Set",
            min_stock=4,
            reorder_point=8,
            current_stock=20,
            purchase_price=Decimal("150.00"),
            sale_price=Decimal("310.00"),
            shelf_location="C-04",
            default_supplier_id=sup_anatolia.id,
        )
        part_alternator = Part(
            part_code="ALT-ASM-007",
            name="Alternator Assembly 120A",
            oem_code="OEM-23100",
            unit="Piece",
            min_stock=1,
            reorder_point=2,
            current_stock=4,
            purchase_price=Decimal("3200.00"),
            sale_price=Decimal("4800.00"),
            shelf_location="D-09",
            default_supplier_id=sup_euro.id,
        )

        part_oil.compatibilities.extend([
            PartCompatibility(brand="Renault", model="Clio", year_range="2016-2023"),
            PartCompatibility(brand="Fiat", model="Egea", year_range="2015-2024"),
        ])
        part_brake.compatibilities.extend([
            PartCompatibility(brand="Renault", model="Clio", year_range="2015-2021"),
            PartCompatibility(brand="Ford", model="Focus", year_range="2014-2020"),
        ])
        part_clutch.compatibilities.append(
            PartCompatibility(brand="Volkswagen", model="Golf", year_range="2013-2020")
        )
        part_oil_filter.compatibilities.extend([
            PartCompatibility(brand="Renault", model="Clio", year_range="2016-2023"),
            PartCompatibility(brand="Toyota", model="Corolla", year_range="2018-2024"),
        ])
        part_pollen.compatibilities.append(
            PartCompatibility(brand="Fiat", model="Egea", year_range="2015-2024")
        )
        part_alternator.compatibilities.append(
            PartCompatibility(brand="Ford", model="Focus", year_range="2012-2018")
        )

        db.add_all([
            part_oil,
            part_brake,
            part_clutch,
            part_oil_filter,
            part_pollen,
            part_bulb,
            part_wiper,
            part_alternator,
        ])
        db.flush()

        now = datetime.now(timezone.utc)
        movements = [
            StockMovement(
                part_id=part_oil.id,
                user_id=warehouse_manager.id,
                movement_type=MovementType.IN,
                quantity=60,
                movement_date=now - timedelta(days=40),
                note="Initial stock receipt",
            ),
            StockMovement(
                part_id=part_oil.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=36,
                movement_date=now - timedelta(days=15),
                note="Periodic maintenance batch",
            ),
            StockMovement(
                part_id=part_oil.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SALE,
                quantity=18,
                movement_date=now - timedelta(days=5),
                note="Counter sales",
            ),
            StockMovement(
                part_id=part_brake.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=28,
                movement_date=now - timedelta(days=10),
                note="Brake service jobs",
            ),
            StockMovement(
                part_id=part_clutch.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=4,
                movement_date=now - timedelta(days=20),
                note="Transmission repairs",
            ),
            StockMovement(
                part_id=part_oil_filter.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=65,
                movement_date=now - timedelta(days=8),
                note="Oil change services",
            ),
            StockMovement(
                part_id=part_pollen.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=40,
                movement_date=now - timedelta(days=12),
                note="Cabin filter replacements",
            ),
            StockMovement(
                part_id=part_bulb.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SALE,
                quantity=30,
                movement_date=now - timedelta(days=7),
                note="Counter bulb sales",
            ),
            StockMovement(
                part_id=part_wiper.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SALE,
                quantity=10,
                movement_date=now - timedelta(days=14),
                note="Wiper replacements",
            ),
            StockMovement(
                part_id=part_alternator.id,
                user_id=service_advisor.id,
                movement_type=MovementType.SERVICE_USE,
                quantity=1,
                movement_date=now - timedelta(days=95),
                note="Older alternator replacement",
            ),
        ]
        db.add_all(movements)

        placed_order = Order(
            supplier_id=sup_anatolia.id,
            created_by=warehouse_manager.id,
            approved_by=admin.id,
            status=OrderStatus.PLACED,
            order_date=now - timedelta(days=1),
        )
        placed_order.items.append(
            OrderItem(
                part_id=part_brake.id,
                quantity=15,
                received_quantity=0,
                unit_price=part_brake.purchase_price,
            )
        )

        draft_order = Order(
            supplier_id=sup_bosphorus.id,
            created_by=warehouse_manager.id,
            status=OrderStatus.DRAFT,
        )
        draft_order.items.append(
            OrderItem(
                part_id=part_oil_filter.id,
                quantity=40,
                received_quantity=0,
                unit_price=part_oil_filter.purchase_price,
            )
        )

        db.add_all([placed_order, draft_order])
        db.commit()

        analytics_service = AnalyticsService(
            SQLAlchemyPartRepository(db),
            SQLAlchemyOrderRepository(db),
            SQLAlchemyMovementRepository(db),
        )
        analytics_service.run_abc_analysis(
            method=ABCAnalysisMethod.VALUE_BASED,
            days=365,
        )
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()