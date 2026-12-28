from fastapi.testclient import TestClient

from agent.schemas import DraftWorkOrderResponse
from api.main import app
from database.models import WorkOrder
from database.session import get_db
from rag.schemas import MaintenanceAnswer

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_maintenance_endpoint_rejects_empty_question():
    response = client.post(
        "/api/maintenance/ask",
        json={
            "question": "",
            "user": {
                "user_id": "pune-tech-01",
                "plant": "PUNE",
                "role": "TECHNICIAN",
            },
        },
    )

    assert response.status_code == 422


def test_maintenance_endpoint_returns_structured_answer(monkeypatch):
    expected_answer = MaintenanceAnswer(
        status="ANSWERED",
        likely_causes=["Possible sensor feedback mismatch"],
        steps_to_check=["Check the machine status panel"],
        safety_warnings=["Do not reach into moving equipment"],
        citations=[
            {
                "document_title": "Filler FX-200 Troubleshooting Guide",
                "section": "Section 1 - Fault E-41",
            }
        ],
    )

    def fake_ask_maintenance_question(question, user, db, top_k=3):
        assert question == "Filler FX-200 is showing fault E-41."
        assert user.plant == "PUNE"
        assert user.role == "TECHNICIAN"
        return expected_answer

    def fake_get_db():
        yield None

    monkeypatch.setattr(
        "api.main.ask_maintenance_question",
        fake_ask_maintenance_question,
    )
    app.dependency_overrides[get_db] = fake_get_db

    try:
        response = client.post(
            "/api/maintenance/ask",
            json={
                "question": "Filler FX-200 is showing fault E-41.",
                "user": {
                    "user_id": "pune-tech-01",
                    "plant": "PUNE",
                    "role": "TECHNICIAN",
                },
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["status"] == "ANSWERED"
    assert response.json()["likely_causes"] == ["Possible sensor feedback mismatch"]
    assert response.json()["citations"][0]["section"] == "Section 1 - Fault E-41"


def test_work_order_endpoint_creates_pending_request(monkeypatch):
    expected_draft = DraftWorkOrderResponse(
        work_order_id="DRAFT-TEST1234",
        asset_id="PUNE-FILLER-02",
        plant="PUNE",
        fault="Filler FX-200 showing fault E-41",
        priority="HIGH",
        status="PENDING_APPROVAL",
        requested_parts=[],
        total_parts_cost=0,
        requires_plant_manager_approval=False,
    )

    expected_saved = WorkOrder(
        id=101,
        work_order_id="DRAFT-TEST1234",
        asset_id="PUNE-FILLER-02",
        plant="PUNE",
        requested_by="pune-tech-01",
        fault="Filler FX-200 showing fault E-41",
        priority="HIGH",
        status="PENDING_SUPERVISOR",
        total_parts_cost=0,
        requires_plant_manager_approval=False,
    )

    def fake_create_work_order(db, request, user):
        assert request.asset_id == "PUNE-FILLER-02"
        assert user.user_id == "pune-tech-01"
        return expected_draft, expected_saved

    def fake_get_db():
        yield None

    monkeypatch.setattr(
        "api.main.create_work_order",
        fake_create_work_order,
    )
    app.dependency_overrides[get_db] = fake_get_db

    try:
        response = client.post(
            "/api/maintenance/work-orders",
            json={
                "request": {
                    "asset_id": "PUNE-FILLER-02",
                    "fault": "Filler FX-200 showing fault E-41",
                    "priority": "HIGH",
                    "parts": [],
                },
                "user": {
                    "user_id": "pune-tech-01",
                    "plant": "PUNE",
                    "role": "TECHNICIAN",
                },
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["draft"]["work_order_id"] == "DRAFT-TEST1234"
    assert response.json()["database_status"] == "PENDING_SUPERVISOR"


def test_work_order_endpoint_rejects_invalid_priority():
    response = client.post(
        "/api/maintenance/work-orders",
        json={
            "request": {
                "asset_id": "PUNE-FILLER-02",
                "fault": "Filler FX-200 showing fault E-41",
                "priority": "URGENT",
                "parts": [],
            },
            "user": {
                "user_id": "pune-tech-01",
                "plant": "PUNE",
                "role": "TECHNICIAN",
            },
        },
    )

    assert response.status_code == 422


def test_work_order_endpoint_returns_error_for_insufficient_stock(monkeypatch):
    def fake_create_work_order(db, request, user):
        raise ValueError("Insufficient stock for SEAL-PUMP-02.")

    def fake_get_db():
        yield None

    monkeypatch.setattr(
        "api.main.create_work_order",
        fake_create_work_order,
    )
    app.dependency_overrides[get_db] = fake_get_db

    try:
        response = client.post(
            "/api/maintenance/work-orders",
            json={
                "request": {
                    "asset_id": "PUNE-FILLER-02",
                    "fault": "Filler FX-200 showing fault E-41",
                    "priority": "HIGH",
                    "parts": [
                        {
                            "part_no": "SEAL-PUMP-02",
                            "quantity": 100,
                        }
                    ],
                },
                "user": {
                    "user_id": "pune-tech-01",
                    "plant": "PUNE",
                    "role": "TECHNICIAN",
                },
            },
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400
    assert "Insufficient stock" in response.json()["detail"]
