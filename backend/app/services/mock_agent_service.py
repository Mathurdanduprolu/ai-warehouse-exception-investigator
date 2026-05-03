from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.agents.tools.inventory_tools import (
    find_alternate_available_inventory,
    get_bin,
    get_inventory_by_bin,
    get_inventory_by_license_plate,
    get_inventory_by_sku,
)
from app.agents.tools.movement_tools import (
    get_recent_movements_by_license_plate,
    get_recent_movements_by_sku,
)
from app.agents.tools.order_tools import get_order, get_order_items
from app.agents.tools.rule_tools import (
    get_rules_by_type,
    validate_packing_rule,
    validate_picking_rule,
    validate_product_storage_rule,
)
from app.agents.tools.task_tools import (
    get_failed_tasks,
    get_open_replenishment_tasks,
    get_tasks_by_order,
    get_tasks_by_sku,
)
from app.models import ExceptionRecord


SCENARIO_OUTCOMES: dict[str, dict[str, Any]] = {
    "EXC-1001": {
        "root": "Forward pick bin FWD-A-01 has zero available inventory while reserve bin RSV-R-11 has 240 units. No open replenishment task exists, so the short pick was caused by a missing replenishment trigger.",
        "action": "Create emergency replenishment from RSV-R-11 to FWD-A-01, then reassign the failed pick task for ORD-1001.",
        "confidence": 0.94,
        "risk": "MEDIUM",
        "actions": [
            ("CREATE_REPLENISHMENT", "Create emergency replenishment of 120 units from RSV-R-11 to FWD-A-01.", "Restores forward pick availability for ORD-1001 and similar demand.", "MEDIUM", True),
            ("REASSIGN_PICK", "Reassign TASK-PICK-1001 after replenishment is confirmed.", "Allows the order line to continue through packing.", "LOW", False),
            ("SUPERVISOR_REVIEW", "Review replenishment threshold rule for SKU-BATTERY-001.", "Prevents repeated short picks on the same forward bin.", "LOW", True),
        ],
    },
    "EXC-1002": {
        "root": "Order ORD-1002 has ordered quantity 10 and picked quantity 10, but only 8 units are packed. The blocker is a two-unit packing variance at PACK-P-01.",
        "action": "Check pack station inventory, repack the missing two units if found, otherwise create a cycle count for the pack station.",
        "confidence": 0.91,
        "risk": "LOW",
        "actions": [
            ("CREATE_CYCLE_COUNT", "Count SKU-CABLE-002 at PACK-P-01 if the missing two units are not visible.", "Confirms whether the variance is physical or transactional.", "LOW", False),
            ("SUPERVISOR_REVIEW", "Approve staging only after the quantity mismatch is resolved.", "Avoids shipping a short carton.", "LOW", True),
        ],
    },
    "EXC-1003": {
        "root": "SKU-SENSOR-003 exists in FWD-B-04, but the inventory status is BLOCKED. A quality restriction prevents legal picking from that bin.",
        "action": "Do not pick blocked stock. Use alternate available stock from RSV-R-13 or request supervisor release after quality review.",
        "confidence": 0.9,
        "risk": "HIGH",
        "actions": [
            ("MOVE_INVENTORY", "Move available SKU-SENSOR-003 from RSV-R-13 into an eligible pick location.", "Provides compliant stock for ORD-1003.", "MEDIUM", True),
            ("SUPERVISOR_REVIEW", "Review the quality hold before any release decision.", "Prevents use of restricted inventory.", "HIGH", True),
        ],
    },
    "EXC-1004": {
        "root": "The pick task expected source bin FWD-C-02, but the picker scanned FWD-C-09. Both bins contain SKU-MOTOR-004, indicating either a wrong-bin scan or inventory stored outside the expected task location.",
        "action": "Guide the picker to FWD-C-02, validate physical stock in FWD-C-09, and create a cycle count for the unexpected bin.",
        "confidence": 0.87,
        "risk": "MEDIUM",
        "actions": [
            ("REASSIGN_PICK", "Redirect picker to source bin FWD-C-02 for TASK-PICK-1004.", "Completes the order using the expected inventory source.", "LOW", False),
            ("CREATE_CYCLE_COUNT", "Cycle count SKU-MOTOR-004 in FWD-C-09.", "Validates whether product was stored in the wrong bin.", "MEDIUM", False),
        ],
    },
    "EXC-1005": {
        "root": "The task references LP-5005-A, but LP-5005-B was scanned. Recent movement history shows both plates in nearby forward locations, so the likely cause is incorrect license plate selection or stale task assignment.",
        "action": "Verify current plate location, correct the task assignment if LP-5005-B is the intended stock, or guide the picker to LP-5005-A.",
        "confidence": 0.86,
        "risk": "MEDIUM",
        "actions": [
            ("SUPERVISOR_REVIEW", "Verify LP-5005-A and LP-5005-B physical location before confirmation.", "Avoids confirming the wrong handling unit.", "MEDIUM", True),
            ("REASSIGN_PICK", "Correct the task source plate after verification.", "Aligns the task with physical inventory.", "LOW", False),
        ],
    },
    "EXC-1006": {
        "root": "The replenishment task for SKU-BOLT-006 failed because its source bin RSV-R-12 is blocked. Alternate reserve stock is available in RSV-R-13.",
        "action": "Create a new replenishment from RSV-R-13 and leave the blocked source bin untouched until reviewed.",
        "confidence": 0.92,
        "risk": "MEDIUM",
        "actions": [
            ("CREATE_REPLENISHMENT", "Create replacement replenishment from RSV-R-13 to the forward pick bin.", "Restores pick-face stock without using blocked inventory.", "MEDIUM", True),
            ("SUPERVISOR_REVIEW", "Review blocked status on RSV-R-12.", "Determines whether the reserve bin can be released later.", "MEDIUM", True),
        ],
    },
    "EXC-1007": {
        "root": "SKU-CHEM-007 is a hazmat product stored in FWD-E-05, which is not a hazmat-compatible bin. This violates the storage compatibility rule.",
        "action": "Move inventory to HAZ-H-01 and review putaway rules to prevent future incompatible storage.",
        "confidence": 0.96,
        "risk": "CRITICAL",
        "actions": [
            ("MOVE_INVENTORY", "Move SKU-CHEM-007 from FWD-E-05 to HAZ-H-01.", "Restores storage compliance.", "HIGH", True),
            ("UPDATE_MASTER_DATA", "Review putaway and storage controls for hazmat items.", "Prevents recurrence for similar products.", "MEDIUM", True),
        ],
    },
    "EXC-1008": {
        "root": "The attempted pick selected lot ADH-OLD-08, which is expired. A newer available lot exists in reserve.",
        "action": "Block the expired lot, select ADH-NEW-08 for fulfillment, and create a quality review.",
        "confidence": 0.93,
        "risk": "HIGH",
        "actions": [
            ("CREATE_CYCLE_COUNT", "Create quality review and count for expired lot ADH-OLD-08.", "Removes expired stock from pickable flow.", "HIGH", True),
            ("MOVE_INVENTORY", "Replenish or pick from available lot ADH-NEW-08.", "Keeps fulfillment moving with compliant stock.", "MEDIUM", True),
        ],
    },
    "EXC-1009": {
        "root": "VIP order ORD-1009 is within 60 minutes of promised ship time and has a short line. Reserve stock exists, but the pick face is depleted.",
        "action": "Prioritize replenishment for SKU-VALVE-009, escalate to a supervisor, and consider partial shipment only if policy allows.",
        "confidence": 0.89,
        "risk": "CRITICAL",
        "actions": [
            ("CREATE_REPLENISHMENT", "Create priority replenishment for SKU-VALVE-009 from RSV-R-13.", "Protects a VIP shipment close to cutoff.", "HIGH", True),
            ("SUPERVISOR_REVIEW", "Escalate ship decision to supervisor.", "Aligns operational recovery with customer priority.", "HIGH", True),
        ],
    },
    "EXC-1010": {
        "root": "The requested SKU-DISPLAY-010 stock in FWD-B-10 is marked DAMAGED. Available stock exists in reserve, so the task should not consume the damaged inventory.",
        "action": "Do not pick damaged stock. Search alternate bins and trigger shortage handling if good stock cannot be moved in time.",
        "confidence": 0.9,
        "risk": "HIGH",
        "actions": [
            ("MOVE_INVENTORY", "Move available SKU-DISPLAY-010 from RSV-R-11 to an eligible pick bin.", "Provides shippable stock.", "MEDIUM", True),
            ("SUPERVISOR_REVIEW", "Review damaged inventory disposition.", "Prevents damaged stock from entering outbound flow.", "HIGH", True),
        ],
    },
}


AGENT_DEFINITIONS = [
    ("Exception Intake Agent", "Warehouse Exception Classifier", "Classify exception"),
    ("Inventory Investigation Agent", "Inventory Evidence Analyst", "Check inventory evidence"),
    ("Task Investigation Agent", "Warehouse Task Analyst", "Check task evidence"),
    ("Warehouse Rule Agent", "Warehouse Policy and Rule Validator", "Validate warehouse rules"),
    ("Root Cause Agent", "Root Cause Investigator", "Determine root cause"),
    ("Resolution Planner Agent", "Warehouse Resolution Planner", "Create corrective action plan"),
    ("Supervisor Summary Agent", "Operations Communication Specialist", "Prepare supervisor summary"),
]


def collect_evidence(exception: ExceptionRecord, db: Session) -> dict[str, Any]:
    sku = exception.sku or ""
    order_number = exception.order_number
    license_plate = exception.license_plate or ""
    evidence = {
        "exception": {
            "exception_number": exception.exception_number,
            "exception_type": exception.exception_type,
            "severity": exception.severity,
            "description": exception.description,
        },
        "order": get_order(order_number, db) if order_number else None,
        "order_items": get_order_items(order_number, db) if order_number else [],
        "inventory_by_sku": get_inventory_by_sku(sku, db) if sku else [],
        "inventory_by_bin": get_inventory_by_bin(exception.bin_code, db) if exception.bin_code else [],
        "inventory_by_license_plate": get_inventory_by_license_plate(license_plate, db) if license_plate else [],
        "alternate_inventory": find_alternate_available_inventory(sku, db) if sku else [],
        "bin": get_bin(exception.bin_code, db) if exception.bin_code else None,
        "tasks_by_order": get_tasks_by_order(order_number, db) if order_number else [],
        "tasks_by_sku": get_tasks_by_sku(sku, db) if sku else [],
        "failed_tasks": get_failed_tasks(sku, db) if sku else [],
        "open_replenishment_tasks": get_open_replenishment_tasks(sku, db) if sku else [],
        "picking_rule": validate_picking_rule(order_number, sku, db) if sku else {},
        "packing_rule": validate_packing_rule(order_number, db) if order_number else {},
        "storage_rule": validate_product_storage_rule(sku, exception.bin_code, db) if sku and exception.bin_code else {},
        "picking_rules": get_rules_by_type("PICKING", db),
        "quality_rules": get_rules_by_type("QUALITY", db),
        "storage_rules": get_rules_by_type("STORAGE", db),
        "movements_by_sku": get_recent_movements_by_sku(sku, db) if sku else [],
        "movements_by_license_plate": get_recent_movements_by_license_plate(license_plate, db) if license_plate else [],
    }
    return evidence


def _agent_output(agent_name: str, exception: ExceptionRecord, outcome: dict, evidence: dict) -> str:
    if agent_name == "Exception Intake Agent":
        return f"{exception.exception_type} classified as {exception.severity}; investigation should check inventory, tasks, rules, and recent movement evidence."
    if agent_name == "Inventory Investigation Agent":
        alternates = evidence.get("alternate_inventory", [])
        return f"Inventory reviewed for {exception.sku}; {len(alternates)} alternate available stock records found."
    if agent_name == "Task Investigation Agent":
        failed = evidence.get("failed_tasks", [])
        repl = evidence.get("open_replenishment_tasks", [])
        return f"Task review found {len(failed)} failed or blocked tasks and {len(repl)} open replenishment tasks."
    if agent_name == "Warehouse Rule Agent":
        violations = [
            evidence.get("storage_rule", {}).get("valid") is False,
            evidence.get("picking_rule", {}).get("valid") is False,
            evidence.get("packing_rule", {}).get("valid") is False,
        ]
        return f"Rule review found {sum(1 for item in violations if item)} applicable control exceptions."
    if agent_name == "Root Cause Agent":
        return outcome["root"]
    if agent_name == "Resolution Planner Agent":
        return outcome["action"]
    return f"Supervisor summary: {outcome['root']} Recommended next step: {outcome['action']}"


def run_mock_investigation(exception: ExceptionRecord, investigation_id: str, db: Session) -> dict:
    outcome = SCENARIO_OUTCOMES.get(exception.exception_number, SCENARIO_OUTCOMES["EXC-1001"])
    evidence = collect_evidence(exception, db)
    now = datetime.now(UTC).replace(tzinfo=None, microsecond=0)
    logs = []
    for index, (name, role, task) in enumerate(AGENT_DEFINITIONS):
        started = now + timedelta(milliseconds=index * 220)
        duration = 420 + index * 95
        confidence = max(0.72, outcome["confidence"] - (0.03 if index < 4 else 0))
        scoped_evidence = {
            "evidence_reviewed": _evidence_slice(name, evidence),
            "conclusion": _agent_output(name, exception, outcome, evidence),
        }
        logs.append(
            {
                "investigation_id": investigation_id,
                "agent_name": name,
                "agent_role": role,
                "task_name": task,
                "status": "COMPLETED",
                "input_summary": f"Investigate {exception.exception_number} for {exception.sku or exception.order_number}.",
                "output_summary": _agent_output(name, exception, outcome, evidence),
                "evidence_json": scoped_evidence,
                "confidence_score": round(confidence, 2),
                "started_at": started,
                "completed_at": started + timedelta(milliseconds=duration),
                "duration_ms": duration,
            }
        )
    actions = [
        {
            "investigation_id": investigation_id,
            "action_sequence": idx,
            "action_type": action_type,
            "action_description": description,
            "expected_impact": impact,
            "risk_level": risk,
            "requires_approval": approval,
            "status": "PENDING",
        }
        for idx, (action_type, description, impact, risk, approval) in enumerate(
            outcome["actions"], start=1
        )
    ]
    return {
        "investigation_id": investigation_id,
        "exception_number": exception.exception_number,
        "status": "COMPLETED",
        "root_cause_summary": outcome["root"],
        "recommended_action": outcome["action"],
        "confidence_score": outcome["confidence"],
        "risk_level": outcome["risk"],
        "agent_logs": logs,
        "evidence": _flatten_evidence(evidence),
        "recommended_actions": actions,
    }


def _evidence_slice(agent_name: str, evidence: dict) -> dict:
    if "Inventory" in agent_name:
        return {
            "inventory_by_sku": evidence["inventory_by_sku"],
            "alternate_inventory": evidence["alternate_inventory"],
            "inventory_by_bin": evidence["inventory_by_bin"],
        }
    if "Task" in agent_name:
        return {
            "tasks_by_order": evidence["tasks_by_order"],
            "failed_tasks": evidence["failed_tasks"],
            "open_replenishment_tasks": evidence["open_replenishment_tasks"],
        }
    if "Rule" in agent_name:
        return {
            "picking_rule": evidence["picking_rule"],
            "packing_rule": evidence["packing_rule"],
            "storage_rule": evidence["storage_rule"],
        }
    if "Root Cause" in agent_name:
        return {
            "movements_by_sku": evidence["movements_by_sku"],
            "movements_by_license_plate": evidence["movements_by_license_plate"],
            "failed_tasks": evidence["failed_tasks"],
        }
    if "Resolution" in agent_name or "Supervisor" in agent_name:
        return {
            "root_inputs": {
                "inventory": len(evidence["inventory_by_sku"]),
                "tasks": len(evidence["tasks_by_sku"]),
                "rules": [
                    evidence["picking_rule"],
                    evidence["packing_rule"],
                    evidence["storage_rule"],
                ],
            }
        }
    return {"exception": evidence["exception"], "order": evidence["order"]}


def _flatten_evidence(evidence: dict) -> list[dict[str, Any]]:
    return [
        {"category": "Inventory evidence", "items": evidence["inventory_by_sku"][:8]},
        {"category": "Task evidence", "items": evidence["failed_tasks"][:8] or evidence["tasks_by_sku"][:8]},
        {
            "category": "Rule evidence",
            "items": [evidence["picking_rule"], evidence["packing_rule"], evidence["storage_rule"]],
        },
        {"category": "Movement evidence", "items": evidence["movements_by_sku"][:8]},
    ]
