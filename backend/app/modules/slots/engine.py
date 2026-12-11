"""Pure slot engine. It has no database, wallet, HTTP or frontend dependency."""

from __future__ import annotations

import secrets
from collections.abc import Callable

from app.modules.slots.paytables import SLOT_CLASSIC_V1, SlotPaytable

RandBelow = Callable[[int], int]


def _weighted_symbol(paytable: SlotPaytable, randbelow: RandBelow) -> str:
    total = sum(symbol.weight for symbol in paytable.symbols)
    pick = randbelow(total)
    if type(pick) is not int or not 0 <= pick < total:
        raise ValueError("RNG returned a value outside randbelow(n) range")
    for symbol in paytable.symbols:
        if pick < symbol.weight:
            return symbol.code
        pick -= symbol.weight
    raise AssertionError("Unreachable weighted selection state")


def spin(
    paytable: SlotPaytable = SLOT_CLASSIC_V1,
    *,
    randbelow: RandBelow = secrets.randbelow,
) -> tuple[tuple[str, str, str], ...]:
    """Generate a 3x3 grid on the backend using a CSPRNG by default."""
    paytable.validate()
    return tuple(
        (
            _weighted_symbol(paytable, randbelow),
            _weighted_symbol(paytable, randbelow),
            _weighted_symbol(paytable, randbelow),
        )
        for _ in range(3)
    )


def evaluate(
    grid: tuple[tuple[str, str, str], ...],
    stake_grosz: int,
    paytable: SlotPaytable = SLOT_CLASSIC_V1,
) -> int:
    """Return gross payout in grosz (includes returned stake on a win)."""
    paytable.validate()
    if type(stake_grosz) is not int or stake_grosz <= 0:
        raise ValueError("Stake must be a positive integer number of grosz")
    if len(grid) != 3 or any(len(row) != 3 for row in grid):
        raise ValueError("Grid must be exactly 3x3")

    known_symbols = {symbol.code for symbol in paytable.symbols}
    if any(cell not in known_symbols for row in grid for cell in row):
        raise ValueError("Grid contains an unknown symbol")

    middle = grid[1]
    if middle[0] != middle[1] or middle[1] != middle[2]:
        return 0
    multipliers = {symbol.code: symbol.triple_gross_multiplier for symbol in paytable.symbols}
    return stake_grosz * multipliers[middle[0]]
