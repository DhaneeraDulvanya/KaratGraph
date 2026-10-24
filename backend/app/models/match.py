
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class MatchCreate(BaseModel):
    tournament_id: str

    match_number: int = Field(ge=1)

    discipline: Literal["Kata", "Kumite"]

    category: str = Field(
        min_length=2,
        max_length=100,
    )

    competitor_ids: list[str] = Field(
        min_length=1,
        max_length=2,
    )

    duration_minutes: int = Field(
        default=3,
        ge=1,
        le=30,
    )

    status: Literal[
        "scheduled",
        "in_progress",
        "completed",
    ] = "scheduled"

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class MatchUpdate(BaseModel):
    match_number: int | None = Field(
        default=None,
        ge=1,
    )

    discipline: Literal["Kata", "Kumite"] | None = None

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    competitor_ids: list[str] | None = Field(
        default=None,
        min_length=1,
        max_length=2,
    )

    duration_minutes: int | None = Field(
        default=None,
        ge=1,
        le=30,
    )

    status: Literal[
        "scheduled",
        "in_progress",
        "completed",
    ] | None = None

    model_config = ConfigDict(
        str_strip_whitespace=True
    )
