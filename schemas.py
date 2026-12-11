"""Pydantic models: they validate incoming data and shape outgoing data."""

import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

# A string with spaces trimmed that must contain at least 1 character.
NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class RecordCreate(BaseModel):
    """Data the CLIENT sends when creating a record (no id!)."""

    title: str = Field(min_length=3, max_length=100)
    amount: float = Field(gt=0)  # gt = "greater than"
    type: Literal["income", "expense"]
    date: datetime.date
    category: NonEmptyText


class RecordResponse(BaseModel):
    """Data the SERVER returns: everything in RecordCreate plus the id."""

    id: int
    title: str
    amount: float
    type: Literal["income", "expense"]
    date: datetime.date
    category: str