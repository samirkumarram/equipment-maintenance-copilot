from sqlalchemy.orm import Session

from agent.persistence import save_work_order
from agent.schemas import DraftWorkOrderRequest, DraftWorkOrderResponse
from agent.work_orders import draft_work_order
from database.models import WorkOrder
from integrations.n8n_client import notify_pending_work_order
from rag.access import UserAccess


def create_work_order(
    db: Session, request: DraftWorkOrderRequest, user: UserAccess
) -> tuple[DraftWorkOrderResponse, WorkOrder]:
    """Validate, persist, and notify about a work-order draft."""

    draft = draft_work_order(request=request, user=user)

    saved_work_order = save_work_order(db=db, draft=draft, user=user)

    notification = {
        "work_order_id": saved_work_order.work_order_id,
        "plant": saved_work_order.plant,
        "asset_id": saved_work_order.asset_id,
        "priority": saved_work_order.priority,
        "status": saved_work_order.status,
        "requested_by": saved_work_order.requested_by,
        "total_parts_cost": float(saved_work_order.total_parts_cost),
    }
    notify_pending_work_order(notification)

    return draft, saved_work_order
