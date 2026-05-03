from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.common import model_to_dict, with_session
from app.models import InventoryMovement


def get_recent_movements_by_sku(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(InventoryMovement)
            .where(InventoryMovement.sku == sku)
            .order_by(InventoryMovement.created_at.desc())
            .limit(10)
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_recent_movements_by_license_plate(
    license_plate: str, db: Session | None = None
) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(InventoryMovement)
            .where(InventoryMovement.license_plate == license_plate)
            .order_by(InventoryMovement.created_at.desc())
            .limit(10)
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()

