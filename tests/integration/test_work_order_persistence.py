import pytest
from sqlalchemy import select

from agent.persistence import save_work_order
from agent.schemas import (
    DraftedSparePart,
    DraftWorkOrderResponse,
)
from database.models import AuditEvent, WorkOrder, WorkOrderPart
from database.session import SessionLocal
from rag.access import UserAccess


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture
def user():
    return UserAccess(
        user_id="pune-tech-test",
        plant="PUNE",
        role="TECHNICIAN",
    )


@pytest.fixture
def draft():
    return DraftWorkOrderResponse(
        work_order_id="TEST-WO-PERSIST-001",
        asset_id="PUNE-FILLER-02",
        plant="PUNE",
        fault="Filler FX-200 showing fault E-41",
        priority="HIGH",
        status="PENDING_APPROVAL",
        requested_parts=[
            DraftedSparePart(
                part_no="SEAL-PUMP-02",
                quantity=2,
                unit_cost=18000,
                description="Replacement pump seal",
            )
        ],
        total_parts_cost=36000,
        requires_plant_manager_approval=False,
    )


def test_save_work_order_persists_all_records(db_session, draft, user):
    # Keep the test isolated from any existing record.
    existing = db_session.scalar(
        select(WorkOrder).where(WorkOrder.work_order_id == draft.work_order_id)
    )
    if existing:
        db_session.delete(existing)
        db_session.commit()

    saved = save_work_order(db_session, draft, user)

    assert saved.work_order_id == draft.work_order_id
    assert saved.status == "PENDING_SUPERVISOR"
    assert saved.plant == "PUNE"
    assert saved.requested_by == "pune-tech-test"

    parts = db_session.scalars(
        select(WorkOrderPart).where(WorkOrderPart.work_order_db_id == saved.id)
    ).all()

    assert len(parts) == 1
    assert parts[0].part_no == "SEAL-PUMP-02"
    assert parts[0].quantity == 2
    assert float(parts[0].unit_cost) == 18000

    event = db_session.scalar(
        select(AuditEvent).where(
            AuditEvent.entity_id == draft.work_order_id,
            AuditEvent.action == "WORK_ORDER_DRAFTED",
        )
    )

    assert event is not None
    assert event.actor_id == "pune-tech-test"


def test_database_failure_rolls_back_work_order(db_session, draft, user):
    # Use a unique ID so this test cannot collide with the first test.
    draft.work_order_id = "TEST-WO-ROLLBACK-001"

    def fail_commit():
        raise RuntimeError("Simulated database failure")

    db_session.commit = fail_commit

    with pytest.raises(RuntimeError, match="Simulated database failure"):
        save_work_order(db_session, draft, user)

    # The failed transaction must not leave a saved work order.
    db_session.commit = SessionLocal().commit

    saved = db_session.scalar(
        select(WorkOrder).where(WorkOrder.work_order_id == "TEST-WO-ROLLBACK-001")
    )

    assert saved is None
