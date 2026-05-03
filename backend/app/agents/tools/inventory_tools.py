from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.common import model_to_dict, with_session
from app.models import Bin, Inventory


def get_inventory_by_sku(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(select(Inventory).where(Inventory.sku == sku)).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_inventory_by_bin(bin_code: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(select(Inventory).where(Inventory.bin_code == bin_code)).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_inventory_by_license_plate(license_plate: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(Inventory).where(Inventory.license_plate == license_plate)
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def find_alternate_available_inventory(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(Inventory)
            .where(
                Inventory.sku == sku,
                Inventory.qty_available > 0,
                Inventory.inventory_status == "AVAILABLE",
            )
            .order_by(Inventory.qty_available.desc())
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_bin(bin_code: str, db: Session | None = None) -> dict | None:
    session, should_close = with_session(db)
    try:
        row = session.scalar(select(Bin).where(Bin.bin_code == bin_code))
        return model_to_dict(row) if row else None
    finally:
        if should_close:
            session.close()

