from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Plant = Literal["PUNE", "CHENNAI"]
UserRole = Literal["TECHNICIAN", "CERTIFIED_ENGINEER", "SUPERVISOR"]


class UserAccess(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str = Field(min_length=1)
    plant: Plant
    role: UserRole
    is_certified: bool = False

    def can_access_restricted(self) -> bool:
        return self.role == "SUPERVISOR" or (
            self.role == "CERTIFIED_ENGINEER" and self.is_certified
        )
