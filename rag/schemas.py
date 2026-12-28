from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Plant = Literal["PUNE", "CHENNAI"]
AccessLevel = Literal["GENERAL", "RESTRICTED"]
DocumentType = Literal["MANUAL", "SOP", "TROUBLESHOOTING"]


class DocumentSeed(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str = Field(min_length=1)
    document_type: DocumentType
    machine_model: str = Field(min_length=1)
    section: str = Field(min_length=1)

    plant: Plant
    access_level: AccessLevel

    content: str = Field(min_length=1)


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_title: str = Field(min_length=1)
    section: str = Field(min_length=1)


class GeneratedAnswer(BaseModel):
    """Structured answer returned by the language model."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["ANSWERED", "NOT_FOUND"]
    likely_causes: list[str] = Field(default_factory=list)
    steps_to_check: list[str] = Field(default_factory=list)
    safety_warnings: list[str] = Field(default_factory=list)
    citation_indices: list[int]
    explanation: str = Field(default="")

    @model_validator(mode="after")
    def validate_answered_content(self):
        """Ensure an answered response contains useful information."""

        if self.status == "ANSWERED":
            if not self.likely_causes:
                raise ValueError("An answered response must contain at least one likely cause")

            if not self.steps_to_check:
                raise ValueError("An answered response must contain at least one check step")

            if not self.citation_indices:
                raise ValueError("An answered response must contain at least one citation")

        return self


class MaintenanceAnswer(BaseModel):
    """Final Answer returned by the application."""

    model_config = ConfigDict(extra="forbid")

    status: Literal["ANSWERED", "NOT_FOUND"]
    likely_causes: list[str] = Field(default_factory=list)
    steps_to_check: list[str] = Field(default_factory=list)
    safety_warnings: list[str] = Field(default_factory=list)
    citations: list[Citation] = Field(default_factory=list)
    explanation: str = Field(default="")
