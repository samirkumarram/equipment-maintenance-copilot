from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

from cmms.data import ASSETS, SPARE_PARTS
from cmms.schemas import AssetHistoryResponse, Plant, SparePartCheckResponse

app = FastAPI(title="Mock CMMS API", version="0.1.0")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return the CMMS API health status."""
    return {"status": "healthy"}


@app.get("/api/assets/{asset_id}/history", response_model=AssetHistoryResponse)
def get_asset_history(asset_id: str, plant: Annotated[Plant, Query()]) -> AssetHistoryResponse:
    """Return asset history only when the asset belongs to the requested plant."""
    asset = ASSETS.get(asset_id)

    if asset is None or asset["plant"] != plant:
        raise HTTPException(status_code=404, detail="Asset not found for the requested plant.")

    return AssetHistoryResponse.model_validate(asset)


@app.get("/api/spares/{part_no}", response_model=SparePartCheckResponse)
def check_spare_part(part_no: str, plant: Annotated[Plant, Query()]) -> SparePartCheckResponse:
    """Return spare-part stock and cost for the requested plant."""
    part = SPARE_PARTS.get((part_no, plant))

    if part is None:
        raise HTTPException(status_code=404, detail="Spare part not found for the requested plant.")

    return SparePartCheckResponse.model_validate(part)
