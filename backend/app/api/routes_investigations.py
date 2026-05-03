from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import InvestigationOut, InvestigationRunRequest
from app.services.investigation_service import (
    get_investigation,
    get_investigation_by_exception,
    run_investigation,
)

router = APIRouter(prefix="/api/investigations", tags=["investigations"])


@router.post("/run", response_model=InvestigationOut)
def run(request: InvestigationRunRequest, db: Session = Depends(get_db)) -> dict:
    return run_investigation(request.exception_number, db)


@router.get("/{investigation_id}", response_model=InvestigationOut)
def get_by_id(investigation_id: str, db: Session = Depends(get_db)) -> dict:
    return get_investigation(investigation_id, db)


@router.get("/by-exception/{exception_number}", response_model=InvestigationOut)
def get_by_exception(exception_number: str, db: Session = Depends(get_db)) -> dict:
    return get_investigation_by_exception(exception_number, db)

