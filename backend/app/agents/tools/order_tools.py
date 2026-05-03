from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.tools.common import model_to_dict, with_session
from app.models import Order, OrderItem


def get_order(order_number: str, db: Session | None = None) -> dict | None:
    session, should_close = with_session(db)
    try:
        row = session.scalar(select(Order).where(Order.order_number == order_number))
        return model_to_dict(row) if row else None
    finally:
        if should_close:
            session.close()


def get_order_items(order_number: str, db: Session | None = None) -> list[dict]:
    session, should_close = with_session(db)
    try:
        rows = session.scalars(select(OrderItem).where(OrderItem.order_number == order_number)).all()
        return [model_to_dict(row) for row in rows]
    finally:
        if should_close:
            session.close()

