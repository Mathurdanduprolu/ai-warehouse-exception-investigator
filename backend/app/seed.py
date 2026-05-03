import argparse
import json
from datetime import UTC, date, datetime, timedelta

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import (
    AgentLog,
    Bin,
    ExceptionRecord,
    Inventory,
    InventoryMovement,
    Investigation,
    Order,
    OrderItem,
    Product,
    RecommendedAction,
    Warehouse,
    WarehouseRule,
    WarehouseTask,
)


NOW = datetime.now(UTC).replace(tzinfo=None, microsecond=0)


SCENARIO_PRODUCTS = [
    ("SKU-BATTERY-001", "Lithium battery module", "Electronics", "EA", 12, "AMBIENT", True),
    ("SKU-CABLE-002", "Industrial cable kit", "Electronics", "EA", 10, "AMBIENT", False),
    ("SKU-SENSOR-003", "Optical safety sensor", "Automation", "EA", 6, "AMBIENT", False),
    ("SKU-MOTOR-004", "Servo drive motor", "Automation", "EA", 4, "AMBIENT", False),
    ("SKU-PANEL-005", "Control panel assembly", "Controls", "EA", 1, "AMBIENT", False),
    ("SKU-BOLT-006", "Stainless bolt pack", "Hardware", "CASE", 100, "AMBIENT", False),
    ("SKU-CHEM-007", "Hazmat cleaning chemical", "Chemicals", "EA", 6, "AMBIENT", True),
    ("SKU-ADHESIVE-008", "Industrial adhesive lot controlled", "Chemicals", "EA", 24, "AMBIENT", False),
    ("SKU-VALVE-009", "Priority valve replacement kit", "Hydraulics", "EA", 2, "AMBIENT", False),
    ("SKU-DISPLAY-010", "Operator display screen", "Electronics", "EA", 2, "AMBIENT", False),
]


def _add_products(db):
    products = []
    for i, (sku, desc, cat, uom, pack, temp, hazmat) in enumerate(SCENARIO_PRODUCTS, start=1):
        products.append(
            Product(
                sku=sku,
                description=desc,
                category=cat,
                unit_of_measure=uom,
                case_pack_qty=pack,
                weight=round(0.8 + i * 0.35, 2),
                length=8 + i,
                width=5 + i * 0.5,
                height=3 + i * 0.3,
                temperature_zone=temp,
                hazmat_flag=hazmat,
                serial_controlled_flag=sku in {"SKU-MOTOR-004", "SKU-DISPLAY-010"},
                lot_controlled_flag=sku in {"SKU-CHEM-007", "SKU-ADHESIVE-008"},
                active_flag=True,
            )
        )
    for i in range(11, 26):
        products.append(
            Product(
                sku=f"SKU-GEN-{i:03d}",
                description=f"Warehouse demo product {i:03d}",
                category=["Hardware", "Electronics", "Packaging", "Controls"][i % 4],
                unit_of_measure="EA",
                case_pack_qty=[4, 6, 12, 24][i % 4],
                weight=round(1.2 + i * 0.21, 2),
                length=10 + i,
                width=7 + i * 0.2,
                height=5 + i * 0.15,
                temperature_zone="AMBIENT",
                hazmat_flag=False,
                serial_controlled_flag=False,
                lot_controlled_flag=i % 5 == 0,
                active_flag=True,
            )
        )
    db.add_all(products)


def _add_bins(db):
    bins = [
        Bin(warehouse_code="WH-ATL-01", bin_code="FWD-A-01", zone="A", bin_type="FORWARD_PICK", status="ACTIVE", max_capacity_qty=120, current_utilization_pct=0, pick_sequence=1, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="FWD-B-04", zone="B", bin_type="FORWARD_PICK", status="ACTIVE", max_capacity_qty=100, current_utilization_pct=50, pick_sequence=24, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="FWD-C-02", zone="C", bin_type="FORWARD_PICK", status="ACTIVE", max_capacity_qty=80, current_utilization_pct=55, pick_sequence=32, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="FWD-C-09", zone="C", bin_type="FORWARD_PICK", status="ACTIVE", max_capacity_qty=80, current_utilization_pct=30, pick_sequence=39, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="RSV-R-11", zone="R", bin_type="RESERVE", status="ACTIVE", max_capacity_qty=500, current_utilization_pct=48, pick_sequence=111, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="RSV-R-12", zone="R", bin_type="RESERVE", status="BLOCKED", max_capacity_qty=500, current_utilization_pct=65, pick_sequence=112, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="RSV-R-13", zone="R", bin_type="RESERVE", status="ACTIVE", max_capacity_qty=500, current_utilization_pct=35, pick_sequence=113, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="HAZ-H-01", zone="H", bin_type="RESERVE", status="ACTIVE", max_capacity_qty=200, current_utilization_pct=30, pick_sequence=201, temperature_zone="HAZMAT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="PACK-P-01", zone="P", bin_type="PACKING", status="ACTIVE", max_capacity_qty=200, current_utilization_pct=42, pick_sequence=301, temperature_zone="AMBIENT"),
        Bin(warehouse_code="WH-ATL-01", bin_code="DAM-D-01", zone="D", bin_type="DAMAGED", status="ACTIVE", max_capacity_qty=200, current_utilization_pct=20, pick_sequence=401, temperature_zone="AMBIENT"),
    ]
    for zone in ["A", "B", "C", "D", "E"]:
        for idx in range(1, 11):
            code = f"FWD-{zone}-{idx:02d}"
            if code in {b.bin_code for b in bins}:
                continue
            bins.append(
                Bin(
                    warehouse_code="WH-ATL-01",
                    bin_code=code,
                    zone=zone,
                    bin_type="FORWARD_PICK",
                    status="ACTIVE" if idx % 9 else "MAINTENANCE",
                    max_capacity_qty=100 + idx * 5,
                    current_utilization_pct=(idx * 13) % 90,
                    pick_sequence=(ord(zone) - 64) * 10 + idx,
                    temperature_zone="AMBIENT",
                )
            )
    for idx in range(1, 7):
        code = f"RSV-R-{idx:02d}"
        if code in {b.bin_code for b in bins}:
            continue
        bins.append(
            Bin(
                warehouse_code="WH-ATL-01",
                bin_code=code,
                zone="R",
                bin_type="RESERVE",
                status="ACTIVE",
                max_capacity_qty=600,
                current_utilization_pct=30 + idx * 6,
                pick_sequence=100 + idx,
                temperature_zone="AMBIENT",
            )
        )
    db.add_all(bins[:60])


def _add_orders_and_items(db):
    orders = []
    items = []
    scenarios = {
        "ORD-1001": ("SKU-BATTERY-001", 24, 0, 0, "PARTIALLY_PICKED", "SHORT", "PRIORITY"),
        "ORD-1002": ("SKU-CABLE-002", 10, 10, 8, "PACKING", "PICKED", "STANDARD"),
        "ORD-1003": ("SKU-SENSOR-003", 6, 0, 0, "RELEASED", "OPEN", "STANDARD"),
        "ORD-1004": ("SKU-MOTOR-004", 2, 0, 0, "PICKING", "OPEN", "PRIORITY"),
        "ORD-1005": ("SKU-PANEL-005", 1, 0, 0, "PICKING", "OPEN", "STANDARD"),
        "ORD-1009": ("SKU-VALVE-009", 4, 2, 0, "STUCK", "SHORT", "VIP"),
    }
    for index in range(1, 41):
        order_number = f"ORD-{1000 + index}"
        priority = ["STANDARD", "PRIORITY", "VIP"][index % 3]
        status = ["RELEASED", "PICKING", "PACKING", "STAGED", "STUCK"][index % 5]
        if order_number in scenarios:
            _, _, _, _, status, _, priority = scenarios[order_number]
        orders.append(
            Order(
                order_number=order_number,
                warehouse_code="WH-ATL-01",
                customer_name=f"Customer {index:02d}",
                customer_priority=priority,
                carrier=["GroundFast", "ParcelJet", "FreightLine"][index % 3],
                carrier_cutoff_time=["15:30", "17:00", "18:30"][index % 3],
                status=status,
                created_at=NOW - timedelta(hours=10 + index),
                promised_ship_time=NOW + (timedelta(minutes=45) if order_number == "ORD-1009" else timedelta(hours=2 + index % 8)),
            )
        )
        if order_number in scenarios:
            sku, ordered, picked, packed, _, item_status, _ = scenarios[order_number]
            items.append(
                OrderItem(
                    order_number=order_number,
                    sku=sku,
                    ordered_qty=ordered,
                    picked_qty=picked,
                    packed_qty=packed,
                    status=item_status,
                )
            )
        for line in range(1, 4):
            if len(items) >= 100:
                break
            sku_num = 11 + ((index + line) % 15)
            ordered = 2 + ((index + line) % 8)
            picked = ordered if index % 4 else max(0, ordered - 1)
            packed = picked if index % 6 else max(0, picked - 1)
            items.append(
                OrderItem(
                    order_number=order_number,
                    sku=f"SKU-GEN-{sku_num:03d}",
                    ordered_qty=ordered,
                    picked_qty=picked,
                    packed_qty=packed,
                    status="PACKED" if packed == ordered else "PARTIALLY_PICKED",
                )
            )
    db.add_all(orders)
    db.add_all(items[:100])


def _add_inventory(db):
    records = [
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-BATTERY-001", bin_code="FWD-A-01", lot_number="BAT-LOT-01", license_plate="LP-1001-F", qty_on_hand=0, qty_reserved=0, qty_available=0, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=35)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-BATTERY-001", bin_code="RSV-R-11", lot_number="BAT-LOT-02", license_plate="LP-1001-R", qty_on_hand=240, qty_reserved=0, qty_available=240, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(hours=2)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-CABLE-002", bin_code="PACK-P-01", lot_number="CAB-LOT-01", license_plate="LP-2002-P", qty_on_hand=8, qty_reserved=8, qty_available=0, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=20)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-SENSOR-003", bin_code="FWD-B-04", lot_number="SNS-LOT-03", license_plate="LP-3003-F", qty_on_hand=50, qty_reserved=0, qty_available=0, inventory_status="BLOCKED", expiration_date=None, last_updated_at=NOW - timedelta(hours=5)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-SENSOR-003", bin_code="RSV-R-13", lot_number="SNS-LOT-04", license_plate="LP-3003-R", qty_on_hand=30, qty_reserved=0, qty_available=30, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(hours=1)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-MOTOR-004", bin_code="FWD-C-02", lot_number=None, license_plate="LP-4004-A", qty_on_hand=6, qty_reserved=2, qty_available=4, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=80)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-MOTOR-004", bin_code="FWD-C-09", lot_number=None, license_plate="LP-4004-X", qty_on_hand=3, qty_reserved=0, qty_available=3, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=70)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-PANEL-005", bin_code="FWD-D-03", lot_number=None, license_plate="LP-5005-A", qty_on_hand=1, qty_reserved=1, qty_available=0, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=90)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-PANEL-005", bin_code="FWD-D-04", lot_number=None, license_plate="LP-5005-B", qty_on_hand=1, qty_reserved=0, qty_available=1, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=25)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-BOLT-006", bin_code="RSV-R-12", lot_number="BOLT-LOT-06", license_plate="LP-6006-B", qty_on_hand=400, qty_reserved=0, qty_available=0, inventory_status="BLOCKED", expiration_date=None, last_updated_at=NOW - timedelta(hours=6)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-BOLT-006", bin_code="RSV-R-13", lot_number="BOLT-LOT-07", license_plate="LP-6006-C", qty_on_hand=180, qty_reserved=0, qty_available=180, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(hours=3)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-CHEM-007", bin_code="FWD-E-05", lot_number="CHEM-LOT-07", license_plate="LP-7007-A", qty_on_hand=24, qty_reserved=0, qty_available=24, inventory_status="AVAILABLE", expiration_date=date.today() + timedelta(days=180), last_updated_at=NOW - timedelta(hours=4)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-ADHESIVE-008", bin_code="FWD-A-08", lot_number="ADH-OLD-08", license_plate="LP-8008-OLD", qty_on_hand=18, qty_reserved=6, qty_available=12, inventory_status="EXPIRED", expiration_date=date.today() - timedelta(days=5), last_updated_at=NOW - timedelta(hours=9)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-ADHESIVE-008", bin_code="RSV-R-11", lot_number="ADH-NEW-08", license_plate="LP-8008-NEW", qty_on_hand=72, qty_reserved=0, qty_available=72, inventory_status="AVAILABLE", expiration_date=date.today() + timedelta(days=300), last_updated_at=NOW - timedelta(hours=2)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-VALVE-009", bin_code="FWD-A-09", lot_number="VAL-LOT-09", license_plate="LP-9009-F", qty_on_hand=2, qty_reserved=2, qty_available=0, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(minutes=30)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-VALVE-009", bin_code="RSV-R-13", lot_number="VAL-LOT-10", license_plate="LP-9009-R", qty_on_hand=40, qty_reserved=0, qty_available=40, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(hours=1)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-DISPLAY-010", bin_code="FWD-B-10", lot_number=None, license_plate="LP-1010-DMG", qty_on_hand=8, qty_reserved=0, qty_available=0, inventory_status="DAMAGED", expiration_date=None, last_updated_at=NOW - timedelta(hours=7)),
        Inventory(warehouse_code="WH-ATL-01", sku="SKU-DISPLAY-010", bin_code="RSV-R-11", lot_number=None, license_plate="LP-1010-GOOD", qty_on_hand=5, qty_reserved=0, qty_available=5, inventory_status="AVAILABLE", expiration_date=None, last_updated_at=NOW - timedelta(hours=2)),
    ]
    bin_codes = [f"FWD-{zone}-{idx:02d}" for zone in ["A", "B", "C", "D", "E"] for idx in range(1, 11)]
    for idx in range(1, 183):
        sku = f"SKU-GEN-{11 + (idx % 15):03d}"
        records.append(
            Inventory(
                warehouse_code="WH-ATL-01",
                sku=sku,
                bin_code=bin_codes[idx % len(bin_codes)],
                lot_number=f"LOT-{idx:04d}" if idx % 5 == 0 else None,
                license_plate=f"LP-GEN-{idx:04d}",
                qty_on_hand=20 + (idx % 80),
                qty_reserved=idx % 7,
                qty_available=20 + (idx % 80) - (idx % 7),
                inventory_status=["AVAILABLE", "AVAILABLE", "AVAILABLE", "HOLD"][idx % 4],
                expiration_date=date.today() + timedelta(days=90 + idx) if idx % 5 == 0 else None,
                last_updated_at=NOW - timedelta(minutes=idx * 3),
            )
        )
    db.add_all(records[:200])


def _add_tasks_and_movements(db):
    tasks = [
        WarehouseTask(task_number="TASK-PICK-1001", task_type="PICK", order_number="ORD-1001", sku="SKU-BATTERY-001", source_bin="FWD-A-01", destination_bin="PACK-P-01", requested_qty=24, confirmed_qty=0, status="FAILED", assigned_user="picker-12", exception_code="SHORT_PICK", created_at=NOW - timedelta(minutes=70), updated_at=NOW - timedelta(minutes=60)),
        WarehouseTask(task_number="TASK-PACK-1002", task_type="PACK", order_number="ORD-1002", sku="SKU-CABLE-002", source_bin="PACK-P-01", destination_bin="STAGE-S-01", requested_qty=10, confirmed_qty=8, status="BLOCKED", assigned_user="packer-04", exception_code="PACKING_MISMATCH", created_at=NOW - timedelta(minutes=55), updated_at=NOW - timedelta(minutes=30)),
        WarehouseTask(task_number="TASK-PICK-1003", task_type="PICK", order_number="ORD-1003", sku="SKU-SENSOR-003", source_bin="FWD-B-04", destination_bin="PACK-P-01", requested_qty=6, confirmed_qty=0, status="BLOCKED", assigned_user="picker-08", exception_code="INVENTORY_BLOCKED", created_at=NOW - timedelta(minutes=45), updated_at=NOW - timedelta(minutes=30)),
        WarehouseTask(task_number="TASK-PICK-1004", task_type="PICK", order_number="ORD-1004", sku="SKU-MOTOR-004", source_bin="FWD-C-02", destination_bin="PACK-P-01", requested_qty=2, confirmed_qty=0, status="FAILED", assigned_user="picker-19", exception_code="BIN_MISMATCH", created_at=NOW - timedelta(minutes=48), updated_at=NOW - timedelta(minutes=40)),
        WarehouseTask(task_number="TASK-PICK-1005", task_type="PICK", order_number="ORD-1005", sku="SKU-PANEL-005", source_bin="FWD-D-03", destination_bin="PACK-P-01", requested_qty=1, confirmed_qty=0, status="FAILED", assigned_user="picker-02", exception_code="LICENSE_PLATE_MISMATCH", created_at=NOW - timedelta(minutes=44), updated_at=NOW - timedelta(minutes=39)),
        WarehouseTask(task_number="TASK-REPL-1006", task_type="REPLENISHMENT", order_number=None, sku="SKU-BOLT-006", source_bin="RSV-R-12", destination_bin="FWD-A-06", requested_qty=120, confirmed_qty=0, status="FAILED", assigned_user="forklift-03", exception_code="SOURCE_BIN_BLOCKED", created_at=NOW - timedelta(minutes=90), updated_at=NOW - timedelta(minutes=80)),
        WarehouseTask(task_number="TASK-MOVE-1007", task_type="MOVE", order_number=None, sku="SKU-CHEM-007", source_bin="FWD-E-05", destination_bin="HAZ-H-01", requested_qty=24, confirmed_qty=0, status="OPEN", assigned_user=None, exception_code="RULE_REVIEW", created_at=NOW - timedelta(minutes=15), updated_at=NOW - timedelta(minutes=15)),
        WarehouseTask(task_number="TASK-PICK-1008", task_type="PICK", order_number=None, sku="SKU-ADHESIVE-008", source_bin="FWD-A-08", destination_bin="PACK-P-01", requested_qty=6, confirmed_qty=0, status="BLOCKED", assigned_user="picker-11", exception_code="EXPIRED_LOT", created_at=NOW - timedelta(minutes=35), updated_at=NOW - timedelta(minutes=22)),
        WarehouseTask(task_number="TASK-PICK-1009", task_type="PICK", order_number="ORD-1009", sku="SKU-VALVE-009", source_bin="FWD-A-09", destination_bin="PACK-P-01", requested_qty=4, confirmed_qty=2, status="FAILED", assigned_user="picker-14", exception_code="SHORT_PICK", created_at=NOW - timedelta(minutes=35), updated_at=NOW - timedelta(minutes=28)),
        WarehouseTask(task_number="TASK-PICK-1010", task_type="PICK", order_number=None, sku="SKU-DISPLAY-010", source_bin="FWD-B-10", destination_bin="PACK-P-01", requested_qty=2, confirmed_qty=0, status="BLOCKED", assigned_user="picker-07", exception_code="DAMAGED_STOCK", created_at=NOW - timedelta(minutes=58), updated_at=NOW - timedelta(minutes=50)),
    ]
    for idx in range(11, 121):
        tasks.append(
            WarehouseTask(
                task_number=f"TASK-GEN-{idx:04d}",
                task_type=["PICK", "REPLENISHMENT", "MOVE", "PACK", "CYCLE_COUNT"][idx % 5],
                order_number=f"ORD-{1001 + (idx % 40)}" if idx % 5 != 1 else None,
                sku=f"SKU-GEN-{11 + (idx % 15):03d}",
                source_bin=f"FWD-{['A', 'B', 'C', 'D', 'E'][idx % 5]}-{1 + idx % 10:02d}",
                destination_bin="PACK-P-01" if idx % 2 else f"RSV-R-{1 + idx % 6:02d}",
                requested_qty=1 + (idx % 20),
                confirmed_qty=0 if idx % 7 == 0 else 1 + (idx % 20),
                status=["OPEN", "IN_PROGRESS", "CONFIRMED", "FAILED", "BLOCKED"][idx % 5],
                assigned_user=f"user-{idx % 24:02d}",
                exception_code="AUTO_REVIEW" if idx % 13 == 0 else None,
                created_at=NOW - timedelta(minutes=idx * 4),
                updated_at=NOW - timedelta(minutes=idx * 3),
            )
        )
    movements = [
        InventoryMovement(movement_id="MOV-1001", sku="SKU-BATTERY-001", license_plate="LP-1001-R", from_bin="DOCK-01", to_bin="RSV-R-11", qty=240, movement_type="RECEIPT", created_at=NOW - timedelta(hours=8), created_by="receiver-01", reference_doc="ASN-8841"),
        InventoryMovement(movement_id="MOV-1005A", sku="SKU-PANEL-005", license_plate="LP-5005-A", from_bin="RSV-R-02", to_bin="FWD-D-03", qty=1, movement_type="MOVE", created_at=NOW - timedelta(hours=5), created_by="system", reference_doc="REPL-5005"),
        InventoryMovement(movement_id="MOV-1005B", sku="SKU-PANEL-005", license_plate="LP-5005-B", from_bin="RSV-R-03", to_bin="FWD-D-04", qty=1, movement_type="MOVE", created_at=NOW - timedelta(minutes=45), created_by="forklift-02", reference_doc="MOVE-5005"),
        InventoryMovement(movement_id="MOV-1010", sku="SKU-DISPLAY-010", license_plate="LP-1010-DMG", from_bin="FWD-B-10", to_bin="DAM-D-01", qty=2, movement_type="DAMAGE", created_at=NOW - timedelta(hours=2), created_by="quality-05", reference_doc="DMG-1010"),
    ]
    for idx in range(5, 151):
        movements.append(
            InventoryMovement(
                movement_id=f"MOV-GEN-{idx:04d}",
                sku=f"SKU-GEN-{11 + (idx % 15):03d}",
                license_plate=f"LP-GEN-{idx:04d}",
                from_bin=f"FWD-{['A', 'B', 'C', 'D', 'E'][idx % 5]}-{1 + idx % 10:02d}",
                to_bin=f"RSV-R-{1 + idx % 6:02d}",
                qty=1 + (idx % 50),
                movement_type=["RECEIPT", "PICK", "REPLENISHMENT", "MOVE", "ADJUSTMENT", "DAMAGE", "HOLD_RELEASE"][idx % 7],
                created_at=NOW - timedelta(minutes=idx * 8),
                created_by=f"user-{idx % 18:02d}",
                reference_doc=f"REF-{idx:04d}",
            )
        )
    db.add_all(tasks[:120])
    db.add_all(movements[:150])


def _add_rules_and_exceptions(db):
    rules = [
        ("RULE-PICK-AVAILABLE", "Pick only available inventory", "PICKING", "Picking is allowed only from inventory with AVAILABLE status and positive available quantity.", {"inventory_status": "AVAILABLE", "qty_available": ">0"}, {"allow_pick": True}),
        ("RULE-REPL-THRESHOLD", "Forward pick replenishment threshold", "REPLENISHMENT", "Forward pick bins below minimum should receive a replenishment task from reserve stock.", {"bin_type": "FORWARD_PICK", "min_qty": 24}, {"create_replenishment": True}),
        ("RULE-PACK-QTY", "Packed quantity must match picked quantity", "PACKING", "Packing must reconcile ordered, picked, and packed quantity before staging.", {"packed_qty": "must_equal_picked_qty"}, {"block_staging": True}),
        ("RULE-HAZ-STORAGE", "Hazmat storage compatibility", "STORAGE", "Hazmat products must be stored in a hazmat-compatible temperature zone.", {"hazmat_flag": True}, {"required_temperature_zone": "HAZMAT"}),
        ("RULE-EXPIRY", "Expired lot picking restriction", "QUALITY", "Expired lots cannot be picked and must be placed on quality review.", {"expiration_date": "before_today"}, {"block_inventory": True}),
        ("RULE-DAMAGE", "Damaged stock picking restriction", "QUALITY", "Damaged inventory cannot be picked for customer orders.", {"inventory_status": "DAMAGED"}, {"block_pick": True}),
    ]
    for idx in range(7, 16):
        rules.append(
            (
                f"RULE-GEN-{idx:02d}",
                f"Operational rule {idx:02d}",
                ["PICKING", "REPLENISHMENT", "PACKING", "STORAGE", "QUALITY"][idx % 5],
                f"Demo operational control rule {idx:02d}.",
                {"rule_index": idx, "active": True},
                {"review_required": idx % 2 == 0},
            )
        )
    db.add_all(
        [
            WarehouseRule(
                rule_code=code,
                rule_name=name,
                rule_type=rule_type,
                description=description,
                condition_json=json.dumps(condition),
                action_json=json.dumps(action),
                active_flag=True,
            )
            for code, name, rule_type, description, condition, action in rules
        ]
    )

    exceptions = [
        ("EXC-1001", "SHORT_PICK", "HIGH", "ORD-1001", "SKU-BATTERY-001", "FWD-A-01", "LP-1001-F", "Forward pick bin FWD-A-01 has no available stock for order ORD-1001."),
        ("EXC-1002", "PACKING_MISMATCH", "MEDIUM", "ORD-1002", "SKU-CABLE-002", "PACK-P-01", "LP-2002-P", "Packed quantity is 8 while picked quantity is 10 for order ORD-1002."),
        ("EXC-1003", "INVENTORY_BLOCKED", "HIGH", "ORD-1003", "SKU-SENSOR-003", "FWD-B-04", "LP-3003-F", "Inventory exists in FWD-B-04 but it is blocked by quality status."),
        ("EXC-1004", "BIN_MISMATCH", "MEDIUM", "ORD-1004", "SKU-MOTOR-004", "FWD-C-02", "LP-4004-A", "Picker scanned FWD-C-09 while the task expected FWD-C-02."),
        ("EXC-1005", "LICENSE_PLATE_MISMATCH", "MEDIUM", "ORD-1005", "SKU-PANEL-005", "FWD-D-03", "LP-5005-A", "Task references LP-5005-A but picker scanned LP-5005-B."),
        ("EXC-1006", "REPLENISHMENT_FAILURE", "HIGH", None, "SKU-BOLT-006", "RSV-R-12", "LP-6006-B", "Replenishment failed because reserve source bin RSV-R-12 is blocked."),
        ("EXC-1007", "PRODUCT_RULE_VIOLATION", "CRITICAL", None, "SKU-CHEM-007", "FWD-E-05", "LP-7007-A", "Hazmat product is stored in a non-compatible forward pick bin."),
        ("EXC-1008", "PRODUCT_RULE_VIOLATION", "HIGH", None, "SKU-ADHESIVE-008", "FWD-A-08", "LP-8008-OLD", "Expired lot was selected for a pick attempt."),
        ("EXC-1009", "ORDER_STUCK", "CRITICAL", "ORD-1009", "SKU-VALVE-009", "FWD-A-09", "LP-9009-F", "VIP order promised ship time is within 60 minutes and one line is short."),
        ("EXC-1010", "INVENTORY_BLOCKED", "HIGH", None, "SKU-DISPLAY-010", "FWD-B-10", "LP-1010-DMG", "Task attempted to pick inventory marked as damaged."),
    ]
    db.add_all(
        [
            ExceptionRecord(
                exception_number=number,
                exception_type=etype,
                severity=severity,
                status="OPEN",
                warehouse_code="WH-ATL-01",
                order_number=order,
                sku=sku,
                bin_code=bin_code,
                license_plate=lp,
                reported_by="exception-monitor",
                reported_at=NOW - timedelta(minutes=idx * 12),
                description=description,
            )
            for idx, (number, etype, severity, order, sku, bin_code, lp, description) in enumerate(exceptions, start=1)
        ]
    )


def seed_database() -> None:
    with SessionLocal() as db:
        exists = db.scalar(select(Warehouse).where(Warehouse.code == "WH-ATL-01"))
        if exists:
            return
        db.add(Warehouse(code="WH-ATL-01", name="Atlanta Fulfillment Center", timezone="America/New_York"))
        _add_products(db)
        _add_bins(db)
        _add_orders_and_items(db)
        _add_inventory(db)
        _add_tasks_and_movements(db)
        _add_rules_and_exceptions(db)
        db.commit()


def reset_and_seed_database() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    seed_database()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Drop all demo tables and reseed data")
    parser.add_argument("--seed", action="store_true", help="Seed data if the database is empty")
    args = parser.parse_args()
    if args.reset:
        reset_and_seed_database()
        print("Database reset and seeded successfully")
    elif args.seed:
        Base.metadata.create_all(bind=engine)
        seed_database()
        print("Database seeded successfully")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
