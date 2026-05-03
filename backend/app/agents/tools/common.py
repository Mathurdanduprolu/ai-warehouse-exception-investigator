from datetime import date, datetime
from typing import Any

from sqlalchemy.orm import Session

from app.database import SessionLocal


def serialize_value(value: Any) -> Any:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def model_to_dict(record: Any) -> dict[str, Any]:
    return {
        column.name: serialize_value(getattr(record, column.name))
        for column in record.__table__.columns
    }


def with_session(db: Session | None = None):
    if db is not None:
        return db, False
    return SessionLocal(), True

