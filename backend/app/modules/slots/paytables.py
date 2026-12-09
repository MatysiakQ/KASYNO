"""Versioned slot configuration. All monetary values are integer grosz."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True, slots=True)
class Symbol:
    code: str
    weight: int
    triple_gross_multiplier: int


@dataclass(frozen=True, slots=True)
class SlotPaytable:
    machine_id: str
    version: int
    rows: int
    columns: int
    symbols: tuple[Symbol, ...]
    evaluated_payline: str = "middle"

    def validate(self) -> None:
        if not isinstance(self.machine_id, str) or not self.machine_id:
            raise ValueError("Invalid machine identity/version")
        if type(self.version) is not int or self.version < 1:
            raise ValueError("Invalid machine identity/version")
        if type(self.rows) is not int or type(self.columns) is not int:
            raise ValueError("MVP machine dimensions must be integers")
        if self.rows != 3 or self.columns != 3:
            raise ValueError("MVP machine must be 3x3")
        if not self.symbols or len({symbol.code for symbol in self.symbols}) != len(self.symbols):
            raise ValueError("Symbols must be non-empty and unique")
        if any(
            not isinstance(symbol.code, str)
            or not symbol.code
            or type(symbol.weight) is not int
            or symbol.weight <= 0
            or type(symbol.triple_gross_multiplier) is not int
            or symbol.triple_gross_multiplier < 0
            for symbol in self.symbols
        ):
            raise ValueError(
                "Symbol weights must be positive integers and multipliers non-negative integers"
            )
        if self.evaluated_payline != "middle":
            raise ValueError("MVP evaluates only the middle payline")


# Explicitly a simulation default, not a final commercial RTP decision.
# A version is immutable: change the values only by introducing version 2.
SLOT_CLASSIC_V1 = SlotPaytable(
    machine_id="classic-3x3",
    version=1,
    rows=3,
    columns=3,
    symbols=(
        Symbol("cherry", 40, 8),
        Symbol("lemon", 30, 10),
        Symbol("bell", 20, 18),
        Symbol("seven", 10, 20),
    ),
)


def theoretical_rtp(paytable: SlotPaytable) -> Fraction:
    """Exact theoretical gross return per unit stake for the middle payline."""
    paytable.validate()
    total_weight = sum(symbol.weight for symbol in paytable.symbols)
    numerator = sum(
        symbol.weight**3 * symbol.triple_gross_multiplier
        for symbol in paytable.symbols
    )
    return Fraction(numerator, total_weight**3)
