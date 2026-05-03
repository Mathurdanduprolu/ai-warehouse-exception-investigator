import json
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.common import model_to_dict, with_session
from app.agents.tools.inventory_tools import get_bin, get_inventory_by_sku
from app.agents.tools.order_tools import get_order_items
from app.models import Product, WarehouseRule


def get_rules_by_type(rule_type: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(WarehouseRule).where(
                WarehouseRule.rule_type == rule_type,
                WarehouseRule.active_flag.is_(True),
            )
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def validate_product_storage_rule(sku: str, bin_code: str, db: Session | None = None) -> dict:
    session, should_close = with_session(db)
    try:
        product = session.scalar(select(Product).where(Product.sku == sku))
        bin_record = get_bin(bin_code, session)
        if not product or not bin_record:
            return {"valid": False, "message": "Product or bin was not found"}
        if product.hazmat_flag and bin_record["temperature_zone"] != "HAZMAT":
            return {
                "valid": False,
                "rule_code": "RULE-HAZ-STORAGE",
                "message": "Hazmat inventory is stored outside a compatible hazmat zone",
                "required_zone": "HAZMAT",
                "actual_zone": bin_record["temperature_zone"],
            }
        return {"valid": True, "message": "No storage compatibility violation detected"}
    finally:
        if should_close:
            session.close()


def validate_picking_rule(order_number: str | None, sku: str, db: Session | None = None) -> dict:
    session, should_close = with_session(db)
    try:
        inventory = get_inventory_by_sku(sku, session)
        blocked = [
            row for row in inventory
            if row["inventory_status"] in {"BLOCKED", "DAMAGED", "EXPIRED", "HOLD"}
        ]
        expired = [
            row for row in inventory
            if row["expiration_date"] and row["expiration_date"] < date.today().isoformat()
        ]
        return {
            "valid": not blocked and not expired,
            "order_number": order_number,
            "blocked_or_restricted_inventory": blocked,
            "expired_lots": expired,
            "message": "Picking is permitted only from available, unexpired, unrestricted stock",
        }
    finally:
        if should_close:
            session.close()


def validate_packing_rule(order_number: str, db: Session | None = None) -> dict:
    session, should_close = with_session(db)
    try:
        items = get_order_items(order_number, session)
        mismatches = [
            item for item in items
            if item["picked_qty"] != item["packed_qty"] and item["picked_qty"] > 0
        ]
        return {
            "valid": len(mismatches) == 0,
            "order_number": order_number,
            "mismatches": mismatches,
            "rule": "Packed quantity must reconcile with picked quantity before staging",
        }
    finally:
        if should_close:
            session.close()


def decode_rule(rule: dict) -> dict:
    decoded = dict(rule)
    for key in ["condition_json", "action_json"]:
        if key in decoded and isinstance(decoded[key], str):
            decoded[key] = json.loads(decoded[key])
    return decoded

