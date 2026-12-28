from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from cmms.schemas import Plant

Priority = Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class SparePartRequest(BaseModel):
    """A spare part requested for a maintenance work order."""

    model_config = ConfigDict(extra="forbid")

    part_no: str = Field(min_length=1)
    quantity: int = Field(gt=0)


class DraftedSparePart(BaseModel):
    model_config = ConfigDict(extra="forbid")

    part_no: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_cost: float = Field(ge=0)
    description: str = Field(min_length=1)


class DraftWorkOrderRequest(BaseModel):
    """Input required to draft a maintenance work order."""

    model_config = ConfigDict(extra="forbid")

    asset_id: str = Field(min_length=1)
    fault: str = Field(min_length=1, max_length=1000)
    priority: Priority
    parts: list[SparePartRequest] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_unique_parts(self):
        part_numbers = [part.part_no for part in self.parts]

        if len(part_numbers) != len(set(part_numbers)):
            raise ValueError("A spare part can only appear once in a request.")

        return self


class DraftWorkOrderResponse(BaseModel):
    """A work order and its part requests awaiting human approval."""

    model_config = ConfigDict(extra="forbid")

    work_order_id: str
    asset_id: str
    plant: Plant
    fault: str
    priority: Priority
    status: Literal["PENDING_APPROVAL"] = "PENDING_APPROVAL"
    requested_parts: list[DraftedSparePart]
    total_parts_cost: float = Field(ge=0)
    requires_plant_manager_approval: bool
