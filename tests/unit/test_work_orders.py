import pytest

from agent import work_orders
from agent.schemas import (
    DraftWorkOrderRequest,
    SparePartRequest,
)
from cmms.schemas import (
    AssetHistoryResponse,
    SparePartCheckResponse,
)
from rag.access import UserAccess


@pytest.fixture
def pune_technician():
    return UserAccess(
        user_id="pune-tech-01",
        plant="PUNE",
        role="TECHNICIAN",
    )


def test_draft_work_order_stays_pending(monkeypatch, pune_technician):
    asset = AssetHistoryResponse(
        asset_id="PUNE-FILLER-02",
        machine_model="FX-200",
        plant="PUNE",
    )

    part = SparePartCheckResponse(
        part_no="SEAL-PUMP-02",
        plant="PUNE",
        description="Replacement pump seal",
        available_stock=2,
        unit_cost=18000.0,
    )

    monkeypatch.setattr(
        work_orders,
        "get_asset_history",
        lambda **kwargs: asset,
    )
    monkeypatch.setattr(
        work_orders,
        "check_spare_part",
        lambda **kwargs: part,
    )

    request = DraftWorkOrderRequest(
        asset_id="PUNE-FILLER-02",
        fault="Pump seal leakage",
        priority="HIGH",
        parts=[SparePartRequest(part_no="SEAL-PUMP-02", quantity=2)],
    )

    result = work_orders.draft_work_order(request, pune_technician)

    assert result.status == "PENDING_APPROVAL"
    assert result.total_parts_cost == 36000.0
    assert result.requires_plant_manager_approval is False


def test_high_cost_request_requires_plant_manager(monkeypatch, pune_technician):
    asset = AssetHistoryResponse(
        asset_id="PUNE-FILLER-02",
        machine_model="FX-200",
        plant="PUNE",
    )

    part = SparePartCheckResponse(
        part_no="MOTOR-CH-01",
        plant="PUNE",
        description="Replacement motor",
        available_stock=1,
        unit_cost=62000.0,
    )

    monkeypatch.setattr(
        work_orders,
        "get_asset_history",
        lambda **kwargs: asset,
    )
    monkeypatch.setattr(
        work_orders,
        "check_spare_part",
        lambda **kwargs: part,
    )

    request = DraftWorkOrderRequest(
        asset_id="PUNE-FILLER-02",
        fault="Motor replacement required",
        priority="CRITICAL",
        parts=[SparePartRequest(part_no="MOTOR-CH-01", quantity=1)],
    )

    result = work_orders.draft_work_order(request, pune_technician)

    assert result.total_parts_cost == 62000.0
    assert result.requires_plant_manager_approval is True
    assert result.status == "PENDING_APPROVAL"


def test_insufficient_stock_prevents_draft(monkeypatch, pune_technician):
    asset = AssetHistoryResponse(
        asset_id="PUNE-FILLER-02",
        machine_model="FX-200",
        plant="PUNE",
    )

    part = SparePartCheckResponse(
        part_no="SEAL-PUMP-02",
        plant="PUNE",
        description="Replacement pump seal",
        available_stock=1,
        unit_cost=18000.0,
    )

    monkeypatch.setattr(
        work_orders,
        "get_asset_history",
        lambda **kwargs: asset,
    )
    monkeypatch.setattr(
        work_orders,
        "check_spare_part",
        lambda **kwargs: part,
    )

    request = DraftWorkOrderRequest(
        asset_id="PUNE-FILLER-02",
        fault="Pump seal leakage",
        priority="HIGH",
        parts=[SparePartRequest(part_no="SEAL-PUMP-02", quantity=2)],
    )

    with pytest.raises(ValueError, match="Insufficient stock"):
        work_orders.draft_work_order(request, pune_technician)


def test_duplicate_part_numbers_are_rejected():
    with pytest.raises(ValueError, match="only appear once"):
        DraftWorkOrderRequest(
            asset_id="PUNE-FILLER-02",
            fault="Pump seal leakage",
            priority="HIGH",
            parts=[
                SparePartRequest(part_no="SEAL-PUMP-02", quantity=1),
                SparePartRequest(part_no="SEAL-PUMP-02", quantity=2),
            ],
        )


def test_asset_from_another_plant_is_rejected(monkeypatch, pune_technician):
    asset = AssetHistoryResponse(
        asset_id="CHENNAI-FILLER-01",
        machine_model="FX-200",
        plant="CHENNAI",
    )

    monkeypatch.setattr(
        work_orders,
        "get_asset_history",
        lambda **kwargs: asset,
    )

    request = DraftWorkOrderRequest(
        asset_id="CHENNAI-FILLER-01",
        fault="Filler fault",
        priority="HIGH",
    )

    with pytest.raises(ValueError, match="Asset does not belong"):
        work_orders.draft_work_order(request, pune_technician)


def test_spare_part_from_another_plant_is_rejected(
    monkeypatch,
    pune_technician,
):
    asset = AssetHistoryResponse(
        asset_id="PUNE-FILLER-02",
        machine_model="FX-200",
        plant="PUNE",
    )

    part = SparePartCheckResponse(
        part_no="MOTOR-CH-01",
        plant="CHENNAI",
        description="Conveyor drive motor",
        available_stock=1,
        unit_cost=62000.0,
    )

    monkeypatch.setattr(
        work_orders,
        "get_asset_history",
        lambda **kwargs: asset,
    )
    monkeypatch.setattr(
        work_orders,
        "check_spare_part",
        lambda **kwargs: part,
    )

    request = DraftWorkOrderRequest(
        asset_id="PUNE-FILLER-02",
        fault="Motor replacement required",
        priority="CRITICAL",
        parts=[SparePartRequest(part_no="MOTOR-CH-01", quantity=1)],
    )

    with pytest.raises(ValueError, match="Spare part does not belong"):
        work_orders.draft_work_order(request, pune_technician)
