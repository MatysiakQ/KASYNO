import uuid
from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr


class RouletteBetIn(BaseModel):
    """One bet. ``selection`` is a list of numbers (straight, split, ...) or a word
    (``"red"``, ``"odd"``, ``"low"``) / dozen or column number as text (``"1"``-``"3"``)."""

    model_config = ConfigDict(extra="forbid")
    kind: StrictStr
    selection: list[StrictInt] | StrictStr
    stake_grosz: StrictInt


class RouletteSpinIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bets: Annotated[list[RouletteBetIn], Field(min_length=1, max_length=100)]


class SlotSpinIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stake_grosz: StrictInt


class RoundRead(BaseModel):
    """Settled round, contract from the wiki (Architektura-I-Bezpieczenstwo)."""

    roundId: uuid.UUID
    game: str
    bet: int
    result: dict[str, Any]
    payout: int
    balance: int
    createdAt: datetime
