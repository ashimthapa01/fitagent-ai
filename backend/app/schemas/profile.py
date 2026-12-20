
from datetime import datetime
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


class ProfileUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    experience_level: Literal[
        "beginner",
        "intermediate",
        "advanced"
    ] | None = None

    fitness_goal: str | None = Field(
        default=None,
        max_length=100
    )

    equipment_preferences: dict[str, bool] = Field(
        default_factory=dict,
        max_length=30
    )

    timezone: str = Field(
        default="UTC",
        max_length=64
    )

    preferred_weight_unit: Literal["kg", "lb"] = "lb"

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Invalid timezone")

        return value


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    display_name: str | None
    experience_level: str | None
    fitness_goal: str | None
    equipment_preferences: dict[str, bool]
    timezone: str
    preferred_weight_unit: str
    created_at: datetime
    updated_at: datetime

