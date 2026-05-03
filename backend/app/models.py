from datetime import UTC, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String, unique=True, index=True)
    name: Mapped[str] = mapped_column(String)
    timezone: Mapped[str] = mapped_column(String)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sku: Mapped[str] = mapped_column(String, unique=True, index=True)
    description: Mapped[str] = mapped_column(String)
    category: Mapped[str] = mapped_column(String)
    unit_of_measure: Mapped[str] = mapped_column(String)
    case_pack_qty: Mapped[int] = mapped_column(Integer)
    weight: Mapped[float] = mapped_column(Float)
    length: Mapped[float] = mapped_column(Float)
    width: Mapped[float] = mapped_column(Float)
    height: Mapped[float] = mapped_column(Float)
    temperature_zone: Mapped[str] = mapped_column(String)
    hazmat_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    serial_controlled_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    lot_controlled_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    active_flag: Mapped[bool] = mapped_column(Boolean, default=True)


class Bin(Base):
    __tablename__ = "bins"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warehouse_code: Mapped[str] = mapped_column(String, index=True)
    bin_code: Mapped[str] = mapped_column(String, unique=True, index=True)
    zone: Mapped[str] = mapped_column(String)
    bin_type: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    max_capacity_qty: Mapped[int] = mapped_column(Integer)
    current_utilization_pct: Mapped[float] = mapped_column(Float)
    pick_sequence: Mapped[int] = mapped_column(Integer)
    temperature_zone: Mapped[str] = mapped_column(String)


class Inventory(Base):
    __tablename__ = "inventory"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warehouse_code: Mapped[str] = mapped_column(String, index=True)
    sku: Mapped[str] = mapped_column(String, index=True)
    bin_code: Mapped[str] = mapped_column(String, index=True)
    lot_number: Mapped[str | None] = mapped_column(String, nullable=True)
    license_plate: Mapped[str | None] = mapped_column(String, index=True, nullable=True)
    qty_on_hand: Mapped[int] = mapped_column(Integer)
    qty_reserved: Mapped[int] = mapped_column(Integer)
    qty_available: Mapped[int] = mapped_column(Integer)
    inventory_status: Mapped[str] = mapped_column(String)
    expiration_date: Mapped[datetime | None] = mapped_column(Date, nullable=True)
    last_updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_number: Mapped[str] = mapped_column(String, unique=True, index=True)
    warehouse_code: Mapped[str] = mapped_column(String, index=True)
    customer_name: Mapped[str] = mapped_column(String)
    customer_priority: Mapped[str] = mapped_column(String)
    carrier: Mapped[str] = mapped_column(String)
    carrier_cutoff_time: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    promised_ship_time: Mapped[datetime] = mapped_column(DateTime)
    items: Mapped[list["OrderItem"]] = relationship(back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    order_number: Mapped[str] = mapped_column(ForeignKey("orders.order_number"), index=True)
    sku: Mapped[str] = mapped_column(String, index=True)
    ordered_qty: Mapped[int] = mapped_column(Integer)
    picked_qty: Mapped[int] = mapped_column(Integer)
    packed_qty: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String)
    order: Mapped[Order] = relationship(back_populates="items")


class WarehouseTask(Base):
    __tablename__ = "warehouse_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task_number: Mapped[str] = mapped_column(String, unique=True, index=True)
    task_type: Mapped[str] = mapped_column(String)
    order_number: Mapped[str | None] = mapped_column(String, index=True, nullable=True)
    sku: Mapped[str] = mapped_column(String, index=True)
    source_bin: Mapped[str | None] = mapped_column(String, nullable=True)
    destination_bin: Mapped[str | None] = mapped_column(String, nullable=True)
    requested_qty: Mapped[int] = mapped_column(Integer)
    confirmed_qty: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String)
    assigned_user: Mapped[str | None] = mapped_column(String, nullable=True)
    exception_code: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class InventoryMovement(Base):
    __tablename__ = "inventory_movements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    movement_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    sku: Mapped[str] = mapped_column(String, index=True)
    license_plate: Mapped[str | None] = mapped_column(String, index=True, nullable=True)
    from_bin: Mapped[str | None] = mapped_column(String, nullable=True)
    to_bin: Mapped[str | None] = mapped_column(String, nullable=True)
    qty: Mapped[int] = mapped_column(Integer)
    movement_type: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    created_by: Mapped[str] = mapped_column(String)
    reference_doc: Mapped[str | None] = mapped_column(String, nullable=True)


class WarehouseRule(Base):
    __tablename__ = "warehouse_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rule_code: Mapped[str] = mapped_column(String, unique=True, index=True)
    rule_name: Mapped[str] = mapped_column(String)
    rule_type: Mapped[str] = mapped_column(String, index=True)
    description: Mapped[str] = mapped_column(Text)
    condition_json: Mapped[str] = mapped_column(Text)
    action_json: Mapped[str] = mapped_column(Text)
    active_flag: Mapped[bool] = mapped_column(Boolean, default=True)


class ExceptionRecord(Base):
    __tablename__ = "exceptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exception_number: Mapped[str] = mapped_column(String, unique=True, index=True)
    exception_type: Mapped[str] = mapped_column(String, index=True)
    severity: Mapped[str] = mapped_column(String, index=True)
    status: Mapped[str] = mapped_column(String, index=True)
    warehouse_code: Mapped[str] = mapped_column(String, index=True)
    order_number: Mapped[str | None] = mapped_column(String, nullable=True)
    sku: Mapped[str | None] = mapped_column(String, nullable=True)
    bin_code: Mapped[str | None] = mapped_column(String, nullable=True)
    license_plate: Mapped[str | None] = mapped_column(String, nullable=True)
    reported_by: Mapped[str] = mapped_column(String)
    reported_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    description: Mapped[str] = mapped_column(Text)


class Investigation(Base):
    __tablename__ = "investigations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    investigation_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    exception_number: Mapped[str] = mapped_column(String, index=True)
    status: Mapped[str] = mapped_column(String)
    root_cause_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    recommended_action: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    risk_level: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class AgentLog(Base):
    __tablename__ = "agent_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    investigation_id: Mapped[str] = mapped_column(String, index=True)
    agent_name: Mapped[str] = mapped_column(String)
    agent_role: Mapped[str] = mapped_column(String)
    task_name: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    input_summary: Mapped[str] = mapped_column(Text)
    output_summary: Mapped[str] = mapped_column(Text)
    evidence_json: Mapped[str] = mapped_column(Text)
    confidence_score: Mapped[float] = mapped_column(Float)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_ms: Mapped[int] = mapped_column(Integer)


class RecommendedAction(Base):
    __tablename__ = "recommended_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    investigation_id: Mapped[str] = mapped_column(String, index=True)
    action_sequence: Mapped[int] = mapped_column(Integer)
    action_type: Mapped[str] = mapped_column(String)
    action_description: Mapped[str] = mapped_column(Text)
    expected_impact: Mapped[str] = mapped_column(Text)
    risk_level: Mapped[str] = mapped_column(String)
    requires_approval: Mapped[bool] = mapped_column(Boolean, default=False)
    status: Mapped[str] = mapped_column(String, default="PENDING")
