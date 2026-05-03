from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ExceptionOut
from app.services.exception_service import get_exception_or_404, list_exceptions

router = APIRouter(prefix="/api/exceptions", tags=["exceptions"])


@router.get("", response_model=list[ExceptionOut])
def get_exceptions(db: Session = Depends(get_db)) -> list:
    return list_exceptions(db)


@router.get("/{exception_number}", response_model=ExceptionOut)
def get_exception(exception_number: str, db: Session = Depends(get_db)):
    return get_exception_or_404(db, exception_number)

