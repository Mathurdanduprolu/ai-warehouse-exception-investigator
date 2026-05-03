import json
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.crew import run_live_crew_investigation
from app.config import get_settings
from app.models import AgentLog, ExceptionRecord, Investigation, RecommendedAction
from app.services.exception_service import get_exception_or_404
from app.services.mock_agent_service import run_mock_investigation


def run_investigation(exception_number: str, db: Session) -> dict:
    settings = get_settings()
    exception = get_exception_or_404(db, exception_number)
    investigation_id = f"INV-{uuid4().hex[:10].upper()}"
    exception.status = "INVESTIGATING"
    db.add(exception)
    db.commit()
    db.refresh(exception)

    if settings.is_mock_mode:
        result = run_mock_investigation(exception, investigation_id, db)
    elif settings.agent_execution_mode.lower() == "live":
        result = run_live_crew_investigation(
            exception=exception,
            investigation_id=investigation_id,
            db=db,
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )
    else:
        raise HTTPException(
            status_code=400,
            detail="AGENT_EXECUTION_MODE must be either mock or live.",
        )

    persist_investigation_result(result, db)
    exception.status = "RECOMMENDED"
    db.add(exception)
    db.commit()
    return get_investigation(investigation_id, db)


def persist_investigation_result(result: dict, db: Session) -> None:
    completed_at = datetime.now(UTC).replace(tzinfo=None, microsecond=0)
    investigation = Investigation(
        investigation_id=result["investigation_id"],
        exception_number=result["exception_number"],
        status=result.get("status", "COMPLETED"),
        root_cause_summary=result["root_cause_summary"],
        recommended_action=result["recommended_action"],
        confidence_score=result["confidence_score"],
        risk_level=result["risk_level"],
        created_at=completed_at,
        completed_at=completed_at,
    )
    db.add(investigation)
    for log in result["agent_logs"]:
        db.add(
            AgentLog(
                investigation_id=log["investigation_id"],
                agent_name=log["agent_name"],
                agent_role=log["agent_role"],
                task_name=log["task_name"],
                status=log["status"],
                input_summary=log["input_summary"],
                output_summary=log["output_summary"],
                evidence_json=json.dumps(log["evidence_json"], default=str),
                confidence_score=log["confidence_score"],
                started_at=log["started_at"],
                completed_at=log["completed_at"],
                duration_ms=log["duration_ms"],
            )
        )
    for action in result["recommended_actions"]:
        db.add(RecommendedAction(**action))
    db.commit()


def get_investigation(investigation_id: str, db: Session) -> dict:
    investigation = db.scalar(
        select(Investigation).where(Investigation.investigation_id == investigation_id)
    )
    if not investigation:
        raise HTTPException(status_code=404, detail=f"Investigation {investigation_id} was not found")
    logs = db.scalars(
        select(AgentLog)
        .where(AgentLog.investigation_id == investigation_id)
        .order_by(AgentLog.started_at)
    ).all()
    actions = db.scalars(
        select(RecommendedAction)
        .where(RecommendedAction.investigation_id == investigation_id)
        .order_by(RecommendedAction.action_sequence)
    ).all()
    parsed_logs = [
        {
            "id": log.id,
            "investigation_id": log.investigation_id,
            "agent_name": log.agent_name,
            "agent_role": log.agent_role,
            "task_name": log.task_name,
            "status": log.status,
            "input_summary": log.input_summary,
            "output_summary": log.output_summary,
            "evidence_json": json.loads(log.evidence_json),
            "confidence_score": log.confidence_score,
            "started_at": log.started_at,
            "completed_at": log.completed_at,
            "duration_ms": log.duration_ms,
        }
        for log in logs
    ]
    evidence = [
        {
            "category": log["agent_name"],
            "items": [log["evidence_json"]],
        }
        for log in parsed_logs
    ]
    return {
        "investigation_id": investigation.investigation_id,
        "exception_number": investigation.exception_number,
        "status": investigation.status,
        "root_cause_summary": investigation.root_cause_summary or "",
        "recommended_action": investigation.recommended_action or "",
        "confidence_score": investigation.confidence_score or 0,
        "risk_level": investigation.risk_level or "MEDIUM",
        "created_at": investigation.created_at,
        "completed_at": investigation.completed_at,
        "agent_logs": parsed_logs,
        "evidence": evidence,
        "recommended_actions": [
            {
                "id": action.id,
                "investigation_id": action.investigation_id,
                "action_sequence": action.action_sequence,
                "action_type": action.action_type,
                "action_description": action.action_description,
                "expected_impact": action.expected_impact,
                "risk_level": action.risk_level,
                "requires_approval": action.requires_approval,
                "status": action.status,
            }
            for action in actions
        ],
    }


def get_investigation_by_exception(exception_number: str, db: Session) -> dict:
    investigation = db.scalar(
        select(Investigation)
        .where(Investigation.exception_number == exception_number)
        .order_by(Investigation.created_at.desc())
    )
    if not investigation:
        raise HTTPException(
            status_code=404,
            detail=f"No investigation has been run for {exception_number}",
        )
    return get_investigation(investigation.investigation_id, db)
