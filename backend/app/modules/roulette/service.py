"""Domain orchestration for a single European roulette round.

This module deliberately does not debit or credit a wallet. That integration must
use the wallet owner's agreed transaction and idempotency contract.
"""
from __future__ import annotations

from collections.abc import Callable

from app.modules.roulette.engine import spin
from app.modules.roulette.payouts import RouletteBet, gross_payout, validate_bet


def play_round(
    bets: tuple[RouletteBet, ...],
    *,
    result_generator: Callable[[], int] = spin,
) -> RouletteRound:
    """Validate bets, generate a result and calculate the round's gross payout."""
    if not bets:
        raise ValueError("A roulette round must contain at least one bet")

    for bet in bets:
        validate_bet(bet)

    result = result_generator()
    payout = gross_payout(bets, result)
    stake = sum(bet.stake_grosz for bet in bets)
    return RouletteRound(
        result=result,
        total_stake_grosz=stake,
        gross_payout_grosz=payout,
        net_result_grosz=payout - stake,
    )


from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RouletteRound:
    """Calculated round outcome; this is not a wallet transaction."""

    result: int
    total_stake_grosz: int
    gross_payout_grosz: int
    net_result_grosz: int
