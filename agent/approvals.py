import json

from sqlalchemy.orm import Session

from database.models import ApprovalDecision, AuditEvent, WorkOrder
from rag.access import UserAccess


def decide_supervisor_approval(
    db: Session, work_order_id: str, user: UserAccess, decision: str, reason: str | None = None
) -> WorkOrder:
    """Approve or reject a work order as its plant maintenance supervisor."""

    if user.role != "SUPERVISOR":
        raise ValueError("Only a maintenance supervisor can decide this request.")

    decision = decision.upper()

    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED.")

    if decision == "REJECTED" and not reason:
        raise ValueError("A rejection reason is required.")

    try:
        work_order = (
            db.query(WorkOrder)
            .filter(WorkOrder.work_order_id == work_order_id)
            .with_for_update()
            .first()
        )

        if work_order is None:
            raise ValueError("Work order not found.")

        if work_order.plant != user.plant:
            raise ValueError("You cannot decide a work order from another plant.")

        if work_order.status != "PENDING_SUPERVISOR":
            raise ValueError("This work order is not awaiting supervisor approval.")

        if decision == "REJECTED":
            work_order.status = "REJECTED"
        elif work_order.requires_plant_manager_approval:
            work_order.status = "PENDING_PLANT_MANAGER"
        else:
            work_order.status = "APPROVED"

        approval = ApprovalDecision(
            work_order_db_id=work_order.id,
            approval_level="SUPERVISOR",
            decision=decision,
            decided_by=user.user_id,
            reason=reason,
        )
        db.add(approval)

        audit_event = AuditEvent(
            entity_type="WORK_ORDER",
            entity_id=work_order.work_order_id,
            action=f"SUPERVISOR_{decision}",
            actor_id=user.user_id,
            details=json.dumps(
                {
                    "plant": work_order.plant,
                    "decision": decision,
                    "reason": reason,
                    "new_status": work_order.status,
                }
            ),
        )
        db.add(audit_event)

        db.commit()
        db.refresh(work_order)
        return work_order

    except Exception:
        db.rollback()
        raise


def decide_plant_manager_approval(
    db: Session,
    work_order_id: str,
    manager_id: str,
    plant: str,
    decision: str,
    reason: str | None = None,
) -> WorkOrder:
    """Approve or reject a high-value work order as the plant manager."""

    decision = decision.upper()

    if decision not in {"APPROVED", "REJECTED"}:
        raise ValueError("Decision must be APPROVED or REJECTED.")

    if decision == "REJECTED" and not reason:
        raise ValueError("A rejection reason is required.")

    try:
        work_order = (
            db.query(WorkOrder)
            .filter(WorkOrder.work_order_id == work_order_id)
            .with_for_update()
            .first()
        )

        if work_order is None:
            raise ValueError("Work order not found.")

        if work_order.plant != plant:
            raise ValueError("You cannot decide a work order from another plant.")

        if not work_order.requires_plant_manager_approval:
            raise ValueError("This work order does not require plant-manager approval.")

        if work_order.status != "PENDING_PLANT_MANAGER":
            raise ValueError("This work order is not awaiting plant-manager approval.")

        work_order.status = "APPROVED" if decision == "APPROVED" else "REJECTED"

        approval = ApprovalDecision(
            work_order_db_id=work_order.id,
            approval_level="PLANT_MANAGER",
            decision=decision,
            decided_by=manager_id,
            reason=reason,
        )
        db.add(approval)

        audit_event = AuditEvent(
            entity_type="WORK_ORDER",
            entity_id=work_order.work_order_id,
            action=f"PLANT_MANAGER_{decision}",
            actor_id=manager_id,
            details=json.dumps(
                {
                    "plant": work_order.plant,
                    "decision": decision,
                    "reason": reason,
                    "new_status": work_order.status,
                }
            ),
        )
        db.add(audit_event)

        db.commit()
        db.refresh(work_order)
        return work_order

    except Exception:
        db.rollback()
        raise
