from uuid import uuid4

from agent.schemas import DraftedSparePart, DraftWorkOrderRequest, DraftWorkOrderResponse
from agent.tools import check_spare_part, get_asset_history
from rag.access import UserAccess

PLANT_MANAGER_APPROVAL_THRESHOLD = 50000.0


def draft_work_order(request: DraftWorkOrderRequest, user: UserAccess) -> DraftWorkOrderResponse:
    """Create a pending work-order draft after validating asset and part details."""
    asset = get_asset_history(asset_id=request.asset_id, user=user)

    if asset.plant != user.plant:
        raise ValueError("Asset does not belong to the user's plant.")

    total_parts_cost = 0.0
    drafted_parts: list[DraftedSparePart] = []

    for requested_part in request.parts:
        part = check_spare_part(part_no=requested_part.part_no, user=user)

        if part.plant != user.plant:
            raise ValueError("Spare part does not belong to the user's plant.")

        if part.available_stock < requested_part.quantity:
            raise ValueError(
                f"Insufficient stock for {requested_part.part_no}. "
                f"Available: {part.available_stock}, "
                f"requested: {requested_part.quantity}."
            )
        total_parts_cost += part.unit_cost * requested_part.quantity

        drafted_parts.append(
            DraftedSparePart(
                part_no=part.part_no,
                quantity=requested_part.quantity,
                unit_cost=part.unit_cost,
                description=part.description,
            )
        )

    return DraftWorkOrderResponse(
        work_order_id=f"DRAFT-{uuid4().hex[:8].upper()}",
        asset_id=asset.asset_id,
        plant=user.plant,
        fault=request.fault,
        priority=request.priority,
        status="PENDING_APPROVAL",
        requested_parts=drafted_parts,
        total_parts_cost=total_parts_cost,
        requires_plant_manager_approval=(total_parts_cost > PLANT_MANAGER_APPROVAL_THRESHOLD),
    )
