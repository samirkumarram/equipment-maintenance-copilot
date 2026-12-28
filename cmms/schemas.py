from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Plant = Literal["PUNE", "CHENNAI"]


class WorkOrderSummary(BaseModel):
    """A summary of an existing maintenance work order."""

    model_config = ConfigDict(extra="forbid")

    work_order_id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    status: Literal["OPEN", "IN_PROGRESS", "COMPLETED"]


class AssetHistoryResponse(BaseModel):
    """Asset details and its recent maintenance history."""

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(min_length=1)
    machine_model: str = Field(min_length=1)
    plant: Plant
    recent_fault_codes: list[str] = Field(default_factory=list)
    past_work_orders: list[WorkOrderSummary] = Field(default_factory=list)
    open_jobs: list[WorkOrderSummary] = Field(default_factory=list)


class SparePartCheckResponse(BaseModel):
    """Spare-part availability and pricing for a plant."""

    model_config = ConfigDict(extra="forbid")

    part_no: str = Field(min_length=1)
    plant: Plant
    description: str = Field(min_length=1)
    available_stock: int = Field(ge=0)
    unit_cost: float = Field(ge=0)
    currency: Literal["INR"] = "INR"
