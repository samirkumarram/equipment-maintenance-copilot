import httpx

from api.config import get_settings
from cmms.schemas import AssetHistoryResponse, Plant, SparePartCheckResponse


def get_asset_history(asset_id: str, plant: Plant) -> AssetHistoryResponse:
    """Retrieve asset history from the mock CMMS."""
    settings = get_settings()
    url = f"{settings.cmms_base_url}/api/assets/{asset_id}/history"

    try:
        response = httpx.get(
            url,
            params={"plant": plant},
            timeout=10.0
        )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
        raise RuntimeError("CMMS asset-history request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise ValueError("Asset not found for the requested plant.") from exc
        raise RuntimeError("CMMS asset-history request failed.") from exc
    except httpx.RequestError as exc:
        raise RuntimeError("Could not connect to the CMMS service.") from exc

    return AssetHistoryResponse.model_validate(response.json())


def check_spare_part(part_no: str, plant: Plant) -> SparePartCheckResponse:
    """Retrieve spare-part stock and cost from the mock CMMS."""
    settings = get_settings()
    url = f"{settings.cmms_base_url}/api/spares/{part_no}"

    try:
        response = httpx.get(
            url,
            params={"plant": plant},
            timeout=10.0
        )
        response.raise_for_status()
    except httpx.TimeoutException as exc:
            raise RuntimeError("CMMS spare-part request timed out.") from exc
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise ValueError("Spare part not found for the requested plant.") from exc
        raise RuntimeError("CMMS spare-part request failed.") from exc
    except httpx.RequestError as exc:
        raise RuntimeError("Could not connect to the CMMS service.") from exc

    return SparePartCheckResponse.model_validate(response.json())
