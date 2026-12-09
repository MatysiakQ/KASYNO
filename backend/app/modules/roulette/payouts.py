"""European roulette bet validation and gross payout calculation.

All monetary values are integer grosz. Gross payouts include the returned stake.
"""

from __future__/ import annotations

from dataclasses import dataclass
from typing import TypeAlias

Selection: TypeAlias = tuple[int, ...] | str

RED = frozenset({1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36})
BLACK = frozenset(set(range(1, 37)) - RED)

# European single-zero wheel order (clockwise), retained for wheel-aware UI/rules.
WHEEL_ORDER = (
    0,
    32,
    15,
    19,
    4,
    21,
    2,
    25,
    17,
    34,
    6,
    27,
    13,
    36,
    11,
    30,
    8,
    23,
    10,
    5,
    24,
    16,
    33,
    1,
    20,
    14,
    31,
    9,
    22,
    18,
    29,
    7,
    28,
    12,
    35,
    3,
    26,
)

# Adjacent cells on the standard European roulette layout.
SPLITS = {frozenset((n, n + 1)) for n in range(1, 37) if n % 3 != 0}
SPLITS.update(frozenset((n, n + 3)) for n in range(1, 34))
SPLITS.update({frozenset((0, 1)), frozenset((0, 2)), frozenset((0, 3))})

STREETS = {frozenset((n, n + 1, n + 2)) for n in range(1, 37, 3)}
STREETS.update({frozenset((0, 1, 2)), frozenset((0, 2, 3))})

# A corner starts in the leftmost column of a two-row, two-column block.
CORNERS = {frozenset((n, n + 1, n + 3, n + 4)) for n in range(1, 34) if n % 3 != 0}

SIX_LINES = {frozenset(range(n, n + 6)) for n in range(1, 32, 3)}

GROSS_MULTIPLIERS = {
    "straight": 36,
    "split": 18,
    "street": 12,
    "corner": 9,
    "six_line": 6,
    "dozen": 3,
    "column": 3,
    "red_black": 2,
    "odd_even": 2,
    "low_high": 2,
}


@dataclass(frozen=True, slots=True)
class RouletteBet:
    """One roulette bet; tuple selections represent table numbers."""

    kind: str
    selection: Selection
    stake_grosz: int


def _valid_number_selection(selection: Selection, size: int, layouts: set[frozenset[int]]) -> bool:
    if not isinstance(selection, tuple) or len(selection) != size:
        return False
    if any(type(number) is not int or not 0 <= number <= 36 for number in selection):
        return False
    return len(set(selection)) == size and frozenset(selection) in layouts


def validate_bet(bet: RouletteBet) -> None:
    """Raise ValueError unless the bet is valid for a European roulette table."""
    if type(bet.stake_grosz) is not int or bet.stake_grosz <= 0:
        raise ValueError("Bet stake must be a positive integer number of grosz")

    selection = bet.selection
    if bet.kind == "straight":
        valid = (
            isinstance(selection, tuple)
            and len(selection) == 1
            and type(selection[0]) is int
            and 0 <= selection[0] <= 36
        )
    elif bet.kind == "split":
        valid = _valid_number_selection(selection, 2, SPLITS)
    elif bet.kind == "street":
        valid = _valid_number_selection(selection, 3, STREETS)
    elif bet.kind == "corner":
        valid = _valid_number_selection(selection, 4, CORNERS)
    elif bet.kind == "six_line":
        valid = _valid_number_selection(selection, 6, SIX_LINES)
    elif bet.kind in {"dozen", "column"}:
        valid = isinstance(selection, str) and selection in {"1", "2", "3"}
    elif bet.kind in {"red_black", "odd_even", "low_high"}:
        options = {
            "red_black": {"red", "black"},
            "odd_even": {"odd", "even"},
            "low_high": {"low", "high"},
        }
        valid = isinstance(selection, str) and selection in options[bet.kind]
    else:
        raise ValueError(f"Unsupported bet type: {bet.kind}")

    if not valid:
        raise ValueError(f"Invalid selection for bet type: {bet.kind}")


def _wins(bet: RouletteBet, number: int) -> bool:
    selection = bet.selection
    if bet.kind == "straight":
        return number == selection[0]  # type: ignore[index]
    if bet.kind in {"split", "street", "corner", "six_line"}:
        return number in selection  # type: ignore[operator]
    if number == 0:
        return False
    if bet.kind == "dozen":
        start = (int(selection) - 1) * 12 + 1  # type: ignore[arg-type]
        return start <= number <= start + 11
    if bet.kind == "column":
        return number % 3 == int(selection) % 3  # type: ignore[arg-type]
    if bet.kind == "red_black":
        return number in (RED if selection == "red" else BLACK)
    if bet.kind == "odd_even":
        return number % 2 == (1 if selection == "odd" else 0)
    if bet.kind == "low_high":
        return 1 <= number <= 18 if selection == "low" else 19 <= number <= 36
    raise AssertionError("Bet must be validated before settlement")


def gross_payout(bets: tuple[RouletteBet, ...], result: int) -> int:
    """Return total winning payout in grosz, including returned winning stakes."""
    if type(result) is not int or not 0 <= result <= 36:
        raise ValueError("European roulette result must be an integer between 0 and 36")

    total = 0
    for bet in bets:
        validate_bet(bet)
        if _wins(bet, result):
            total += bet.stake_grosz * GROSS_MULTIPLIERS[bet.kind]
    return total
