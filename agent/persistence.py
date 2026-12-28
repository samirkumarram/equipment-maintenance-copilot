import json
from decimal import Decimal

from sqlalchemy.orm import Session

from agent.schemas import DraftWorkOrderResponse
from database.models import AuditEvent, WorkOrder, WorkOrderPart
from rag.access import UserAccess


def save_work_order(db: Session, draft: DraftWorkOrderResponse, user: UserAccess) -> WorkOrder:
    """Persist a drafted work order, its parts, and its audit event."""

    work_order = WorkOrder(
        work_order_id=draft.work_order_id,
        asset_id=draft.asset_id,
        plant=user.plant,
        requested_by=user.user_id,
        fault=draft.fault,
        priority=draft.priority,
        status="PENDING_SUPERVISOR",
        total_parts_cost=Decimal(str(draft.total_parts_cost)),
        requires_plant_manager_approval=draft.requires_plant_manager_approval,
    )

    try:
        db.add(work_order)
        db.flush()

        for part in draft.requested_parts:
            db.add(
                WorkOrderPart(
                    work_order_db_id=work_order.id,
                    part_no=part.part_no,
                    quantity=part.quantity,
                    unit_cost=Decimal(str(part.unit_cost)),
                )
            )

        audit_event = AuditEvent(
            entity_type="WORK_ORDER",
            entity_id=draft.work_order_id,
            action="WORK_ORDER_DRAFTED",
            actor_id=user.user_id,
            details=json.dumps(
                {
                    "plant": user.plant,
                    "asset_id": draft.asset_id,
                    "status": "PENDING_SUPERVISOR",
                    "total_parts_cost": str(draft.total_parts_cost),
                    "requires_plant_manager_approval": (draft.requires_plant_manager_approval),
                }
            ),
        )

        db.add(audit_event)

        # Save all three records together.
        db.commit()

        return work_order

    except Exception:
        # Undo every change if any database operation fails.
        db.rollback()
        raise
