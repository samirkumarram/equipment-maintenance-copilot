import uuid

import pytest

from agent.approvals import (
    decide_plant_manager_approval,
    decide_supervisor_approval,
)
from database.models import ApprovalDecision, AuditEvent, WorkOrder
from database.session import SessionLocal
from rag.access import UserAccess


@pytest.fixture
def db_session():
    db = SessionLocal()
    work_order_ids = []

    def create_work_order(requires_manager_approval=False):
        work_order_id = f"TEST-APPROVAL-{uuid.uuid4().hex[:12]}"

        work_order = WorkOrder(
            work_order_id=work_order_id,
            asset_id="PUNE-FILLER-02",
            plant="PUNE",
            requested_by="pune-tech-test",
            fault="Test fault E-41",
            priority="HIGH",
            status="PENDING_SUPERVISOR",
            total_parts_cost=62000 if requires_manager_approval else 18000,
            requires_plant_manager_approval=requires_manager_approval,
        )

        db.add(work_order)
        db.commit()
        db.refresh(work_order)
        work_order_ids.append(work_order_id)

        return work_order_id

    db.create_work_order = create_work_order

    try:
        yield db
    finally:
        for work_order_id in work_order_ids:
            work_order = (
                db.query(WorkOrder)
                .filter(WorkOrder.work_order_id == work_order_id)
                .first()
            )

            if work_order:
                db.query(ApprovalDecision).filter(
                    ApprovalDecision.work_order_db_id == work_order.id
                ).delete(synchronize_session=False)

                db.query(AuditEvent).filter(
                    AuditEvent.entity_id == work_order_id
                ).delete(synchronize_session=False)

                db.delete(work_order)

        db.commit()
        db.close()


@pytest.fixture
def supervisor():
    return UserAccess(
        user_id="pune-supervisor-test",
        plant="PUNE",
        role="SUPERVISOR",
    )


def test_supervisor_approves_normal_work_order(db_session, supervisor):
    work_order_id = db_session.create_work_order()

    result = decide_supervisor_approval(
        db_session, work_order_id, supervisor, "APPROVED"
    )

    assert result.status == "APPROVED"

    approval = (
        db_session.query(ApprovalDecision)
        .filter(ApprovalDecision.work_order_db_id == result.id)
        .one()
    )
    assert approval.approval_level == "SUPERVISOR"
    assert approval.decision == "APPROVED"


def test_supervisor_rejects_work_order_with_reason(db_session, supervisor):
    work_order_id = db_session.create_work_order()
    reason = "Existing part can be reused."

    result = decide_supervisor_approval(
        db_session, work_order_id, supervisor, "REJECTED", reason
    )

    assert result.status == "REJECTED"

    approval = (
        db_session.query(ApprovalDecision)
        .filter(ApprovalDecision.work_order_db_id == result.id)
        .one()
    )
    assert approval.reason == reason


def test_high_value_work_order_waits_for_plant_manager(
    db_session, supervisor
):
    work_order_id = db_session.create_work_order(
        requires_manager_approval=True
    )

    result = decide_supervisor_approval(
        db_session, work_order_id, supervisor, "APPROVED"
    )

    assert result.status == "PENDING_PLANT_MANAGER"


def test_plant_manager_approves_high_value_work_order(
    db_session, supervisor
):
    work_order_id = db_session.create_work_order(
        requires_manager_approval=True
    )

    decide_supervisor_approval(
        db_session, work_order_id, supervisor, "APPROVED"
    )

    result = decide_plant_manager_approval(
        db_session,
        work_order_id,
        "pune-manager-test",
        "PUNE",
        "APPROVED",
    )

    assert result.status == "APPROVED"

    approvals = (
        db_session.query(ApprovalDecision)
        .filter(ApprovalDecision.work_order_db_id == result.id)
        .order_by(ApprovalDecision.id)
        .all()
    )

    assert [item.approval_level for item in approvals] == [
        "SUPERVISOR",
        "PLANT_MANAGER",
    ]


def test_technician_cannot_approve_work_order(db_session):
    work_order_id = db_session.create_work_order()

    technician = UserAccess(
        user_id="pune-tech-test",
        plant="PUNE",
        role="TECHNICIAN",
    )

    with pytest.raises(ValueError, match="Only a maintenance supervisor"):
        decide_supervisor_approval(
            db_session, work_order_id, technician, "APPROVED"
        )


def test_supervisor_cannot_approve_another_plants_work_order(db_session):
    work_order_id = db_session.create_work_order()

    chennai_supervisor = UserAccess(
        user_id="chennai-supervisor-test",
        plant="CHENNAI",
        role="SUPERVISOR",
    )

    with pytest.raises(ValueError, match="another plant"):
        decide_supervisor_approval(
            db_session, work_order_id, chennai_supervisor, "APPROVED"
        )
