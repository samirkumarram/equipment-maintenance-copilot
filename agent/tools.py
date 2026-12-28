from cmms.schemas import AssetHistoryResponse, SparePartCheckResponse
from integrations.cmms_client import check_spare_part as cmms_check_spare_part
from integrations.cmms_client import get_asset_history as cmms_get_asset_history
from rag.access import UserAccess


def get_asset_history(asset_id: str, user: UserAccess) -> AssetHistoryResponse:
    """Retrieve maintenane history for an asset in the user's own plant."""
    return cmms_get_asset_history(asset_id=asset_id, plant=user.plant)


def check_spare_part(part_no: str, user: UserAccess) -> SparePartCheckResponse:
    """Check spare-part availability and cost in the user's own plant."""
    return cmms_check_spare_part(part_no=part_no, plant=user.plant)
