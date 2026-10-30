
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


Discipline = Literal["Kata", "Kumite"]
Gender = Literal["Male", "Female"]
EventFormat = Literal["Individual", "Team"]
MatchStatus = Literal["scheduled", "in_progress", "completed"]


class MatchCreate(BaseModel):
    tournament_id: str
    match_number: int = Field(ge=1)

    discipline: Discipline
    gender: Gender
    event_format: EventFormat = "Individual"
    category: str = Field(min_length=2, max_length=100)

    competitor_ids: list[str] = Field(min_length=1, max_length=4)

    duration_minutes: int | None = Field(
        default=None,
        ge=1,
        le=30,
    )

    status: MatchStatus = "scheduled"

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_event(self):
        if self.discipline == "Kumite":
            if self.event_format != "Individual":
                raise ValueError(
                    "Kumite must use Individual format"
                )

            if len(self.competitor_ids) != 2:
                raise ValueError(
                    "Kumite requires exactly 2 competitors"
                )

            if self.duration_minutes is None:
                raise ValueError(
                    "Kumite requires a match duration"
                )

        elif self.discipline == "Kata":
            if self.event_format == "Individual":
                if len(self.competitor_ids) != 1:
                    raise ValueError(
                        "Individual Kata requires exactly 1 player"
                    )

            elif self.event_format == "Team":
                if len(self.competitor_ids) != 4:
                    raise ValueError(
                        "Team Kata requires exactly 4 players"
                    )

            if self.duration_minutes is not None:
                raise ValueError(
                    "Kata must not have a match duration"
                )

        if len(self.competitor_ids) != len(set(self.competitor_ids)):
            raise ValueError(
                "A competitor cannot appear twice in one event"
            )

        return self


class MatchUpdate(BaseModel):
    match_number: int | None = Field(default=None, ge=1)

    discipline: Discipline | None = None
    gender: Gender | None = None
    event_format: EventFormat | None = None

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    competitor_ids: list[str] | None = Field(
        default=None,
        min_length=1,
        max_length=4,
    )

    duration_minutes: int | None = Field(
        default=None,
        ge=1,
        le=30,
    )

    status: MatchStatus | None = None

    model_config = ConfigDict(str_strip_whitespace=True)
