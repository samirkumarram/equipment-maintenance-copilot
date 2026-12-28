from unittest.mock import Mock

from agent import tools
from cmms.schemas import (
    AssetHistoryResponse,
    SparePartCheckResponse,
)
from rag.access import UserAccess


def test_get_asset_history_uses_users_plant(monkeypatch):
    user = UserAccess(
        user_id="pune-tech-01",
        plant="PUNE",
        role="TECHNICIAN",
    )

    expected_response = AssetHistoryResponse(
        asset_id="PUNE-FILLER-02",
        machine_model="FX-200",
        plant="PUNE",
        recent_fault_codes=["E-41"],
    )

    mock_client = Mock(return_value=expected_response)
    monkeypatch.setattr(tools, "cmms_get_asset_history", mock_client)

    result = tools.get_asset_history(
        asset_id="PUNE-FILLER-02",
        user=user,
    )

    assert result == expected_response
    mock_client.assert_called_once_with(
        asset_id="PUNE-FILLER-02",
        plant="PUNE",
    )


def test_check_spare_part_uses_users_plant(monkeypatch):
    user = UserAccess(
        user_id="chennai-tech-01",
        plant="CHENNAI",
        role="TECHNICIAN",
    )

    expected_response = SparePartCheckResponse(
        part_no="MOTOR-CH-01",
        plant="CHENNAI",
        description="Conveyor drive motor",
        available_stock=1,
        unit_cost=62000.0,
    )

    mock_client = Mock(return_value=expected_response)
    monkeypatch.setattr(tools, "cmms_check_spare_part", mock_client)

    result = tools.check_spare_part(
        part_no="MOTOR-CH-01",
        user=user,
    )

    assert result == expected_response
    mock_client.assert_called_once_with(
        part_no="MOTOR-CH-01",
        plant="CHENNAI",
    )
