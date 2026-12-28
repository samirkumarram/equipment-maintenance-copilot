from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from agent.schemas import DraftWorkOrderRequest, DraftWorkOrderResponse
from rag.access import UserAccess


class MaintenanceQuestionRequest(BaseModel):
    """Request body for the maintenance question endpoint."""

    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=2000)
    user: UserAccess


class WorkOrderRequest(BaseModel):
    """Request body for creating a work-order draft."""

    model_config = ConfigDict(extra="forbid")

    request: DraftWorkOrderRequest
    user: UserAccess


class WorkOrderCreationResponse(BaseModel):
    """Response returned after a work order is persisted."""

    draft: DraftWorkOrderResponse
    database_status: str


class WorkOrderDecisionRequest(BaseModel):
    user: UserAccess
    decision: Literal["APPROVED", "REJECTED"]
    reason: str | None = None


class PlantManagerDecisionRequest(BaseModel):
    manager_id: str = Field(min_length=1)
    plant: Literal["PUNE", "CHENNAI"]
    decision: Literal["APPROVED", "REJECTED"]
    reason: str | None = None
