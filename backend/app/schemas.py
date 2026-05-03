from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ExceptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    exception_number: str
    exception_type: str
    severity: str
    status: str
    warehouse_code: str
    order_number: str | None = None
    sku: str | None = None
    bin_code: str | None = None
    license_plate: str | None = None
    reported_by: str
    reported_at: datetime
    description: str


class InvestigationRunRequest(BaseModel):
    exception_number: str


class AgentLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    investigation_id: str
    agent_name: str
    agent_role: str
    task_name: str
    status: str
    input_summary: str
    output_summary: str
    evidence_json: dict[str, Any] | list[Any]
    confidence_score: float
    started_at: datetime
    completed_at: datetime | None = None
    duration_ms: int


class RecommendedActionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    investigation_id: str
    action_sequence: int
    action_type: str
    action_description: str
    expected_impact: str
    risk_level: str
    requires_approval: bool
    status: str


class InvestigationOut(BaseModel):
    investigation_id: str
    exception_number: str
    status: str = "COMPLETED"
    root_cause_summary: str
    recommended_action: str
    confidence_score: float
    risk_level: str
    created_at: datetime | None = None
    completed_at: datetime | None = None
    agent_logs: list[AgentLogOut]
    evidence: list[dict[str, Any]]
    recommended_actions: list[RecommendedActionOut]


class KpiSummaryOut(BaseModel):
    open_exceptions: int
    critical_exceptions: int
    avg_confidence_score: float
    most_common_exception_type: str
    estimated_orders_at_risk: int
    pending_supervisor_approvals: int
    exceptions_by_type: list[dict[str, Any]]
    exceptions_by_severity: list[dict[str, Any]]
    root_causes: list[dict[str, Any]]
    resolution_time_mock: list[dict[str, Any]]


class AdminResetResponse(BaseModel):
    status: str
    message: str


class HealthOut(BaseModel):
    status: str
    app: str
    agent_execution_mode: str

