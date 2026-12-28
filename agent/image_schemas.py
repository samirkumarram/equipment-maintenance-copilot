from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MachineImageExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    machine_model: str | None = Field(
        default=None,
        description="Machine model clearly visible in the image.",
    )

    fault_code: str | None = Field(
        default=None,
        description="Fault or error code clearly visible in the image.",
    )

    confidence: Literal["HIGH", "MEDIUM", "LOW"] = Field(
        description="Confidence in the extracted information.",
    )

    explanation: str = Field(
        description="Brief explanation of what was visible or unclear.",
    )