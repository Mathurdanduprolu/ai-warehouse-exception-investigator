from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ExceptionRecord


def list_exceptions(db: Session) -> list[ExceptionRecord]:
    return list(
        db.scalars(
            select(ExceptionRecord).order_by(
                ExceptionRecord.severity.desc(), ExceptionRecord.reported_at.desc()
            )
        )
    )


def get_exception_or_404(db: Session, exception_number: str) -> ExceptionRecord:
    record = db.scalar(
        select(ExceptionRecord).where(ExceptionRecord.exception_number == exception_number)
    )
    if not record:
        raise HTTPException(status_code=404, detail=f"Exception {exception_number} was not found")
    return record

