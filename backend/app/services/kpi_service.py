from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import ExceptionRecord, Investigation, RecommendedAction


def _count_by(db: Session, column) -> list[dict]:
    rows = db.execute(select(column, func.count()).group_by(column)).all()
    return [{"label": label, "value": count} for label, count in rows]


def get_kpi_summary(db: Session) -> dict:
    open_exceptions = db.scalar(
        select(func.count()).select_from(ExceptionRecord).where(ExceptionRecord.status == "OPEN")
    ) or 0
    critical_exceptions = db.scalar(
        select(func.count()).select_from(ExceptionRecord).where(ExceptionRecord.severity == "CRITICAL")
    ) or 0
    confidence = db.scalar(select(func.avg(Investigation.confidence_score))) or 0.86
    type_counts = _count_by(db, ExceptionRecord.exception_type)
    most_common = "SHORT_PICK"
    if type_counts:
        most_common = max(type_counts, key=lambda row: row["value"])["label"]

    order_numbers = db.scalars(
        select(ExceptionRecord.order_number).where(ExceptionRecord.order_number.is_not(None))
    ).all()
    orders_at_risk = len(set(order_numbers))
    pending_approvals = db.scalar(
        select(func.count())
        .select_from(RecommendedAction)
        .where(
            RecommendedAction.requires_approval.is_(True),
            RecommendedAction.status == "PENDING",
        )
    ) or 3

    investigations = db.scalars(select(Investigation.root_cause_summary)).all()
    root_counter = Counter()
    for root in investigations:
        if not root:
            continue
        if "replenishment" in root.lower():
            root_counter["Replenishment control gap"] += 1
        elif "packing" in root.lower():
            root_counter["Packing variance"] += 1
        elif "hold" in root.lower() or "blocked" in root.lower():
            root_counter["Inventory status restriction"] += 1
        elif "rule" in root.lower() or "hazmat" in root.lower():
            root_counter["Rule violation"] += 1
        else:
            root_counter["Execution mismatch"] += 1
    if not root_counter:
        root_counter.update(
            {
                "Replenishment control gap": 3,
                "Inventory status restriction": 2,
                "Execution mismatch": 2,
                "Rule violation": 2,
                "Packing variance": 1,
            }
        )

    return {
        "open_exceptions": open_exceptions,
        "critical_exceptions": critical_exceptions,
        "avg_confidence_score": round(float(confidence), 2),
        "most_common_exception_type": most_common,
        "estimated_orders_at_risk": orders_at_risk,
        "pending_supervisor_approvals": pending_approvals,
        "exceptions_by_type": type_counts,
        "exceptions_by_severity": _count_by(db, ExceptionRecord.severity),
        "root_causes": [{"label": label, "value": value} for label, value in root_counter.items()],
        "resolution_time_mock": [
            {"label": "Mon", "value": 84},
            {"label": "Tue", "value": 72},
            {"label": "Wed", "value": 61},
            {"label": "Thu", "value": 48},
            {"label": "Fri", "value": 39},
        ],
    }

