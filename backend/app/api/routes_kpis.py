from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import KpiSummaryOut
from app.services.kpi_service import get_kpi_summary

router = APIRouter(prefix="/api/kpis", tags=["kpis"])


@router.get("/summary", response_model=KpiSummaryOut)
def get_summary(db: Session = Depends(get_db)) -> dict:
    return get_kpi_summary(db)

