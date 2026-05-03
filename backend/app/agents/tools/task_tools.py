from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.common import model_to_dict, with_session
from app.models import WarehouseTask


def get_tasks_by_order(order_number: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(WarehouseTask).where(WarehouseTask.order_number == order_number)
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_tasks_by_sku(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(select(WarehouseTask).where(WarehouseTask.sku == sku)).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_failed_tasks(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(WarehouseTask).where(
                WarehouseTask.sku == sku,
                WarehouseTask.status.in_(["FAILED", "BLOCKED"]),
            )
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()


def get_open_replenishment_tasks(sku: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(
            select(WarehouseTask).where(
                WarehouseTask.sku == sku,
                WarehouseTask.task_type == "REPLENISHMENT",
                WarehouseTask.status.in_(["OPEN", "IN_PROGRESS"]),
            )
        ).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()

