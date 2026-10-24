
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class TournamentCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    location: str = Field(min_length=2, max_length=150)
    start_date: date
    end_date: date

    category: Literal[
        "Kata",
        "Kumite",
        "Both",
    ] = "Both"

    description: str = Field(
        default="",
        max_length=1000,
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class TournamentUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=120,
    )
    location: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )
    start_date: date | None = None
    end_date: date | None = None

    category: Literal[
        "Kata",
        "Kumite",
        "Both",
    ] | None = None

    description: str | None = Field(
        default=None,
        max_length=1000,
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )
