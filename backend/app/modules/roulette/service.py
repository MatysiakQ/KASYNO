"""Wallet-bound application service for European roulette."""

from __future__/ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from uuid import UUID

from app.modules.games.wallet_port import WalletPort
from app.modules.roulette.engine import spin
from app.modules.roulette.payouts import RouletteBet, gross_payout, validate_bet

MAX_BETS_PER_SPIN = 100
MAX_TOTAL_STAKE_GROSZ = 10_000_000  # provisional ceiling; confirm with product owner


@dataclass(frozen=True, slots=True)
class RouletteRound:
    """Resolved roulette round before wallet settlement."""

    result: int
    total_stake_grosz: int
    gross_payout_grosz: int
    net_result_grosz: int


def play_round(
    bets: tuple[RouletteBet, ...],
    *,
    result_generator: Callable[[], int] = spin,
) -> RouletteRound:
    """Validate and resolve a round without performing wallet operations."""
    if not bets:
        raise ValueError("A round must contain at least one bet")

    for bet in bets:
        validate_bet(bet)

    result = result_generator()
    payout = gross_payout(bets, result)
    total_stake = sum(bet.stake_grosz for bet in bets)
    return RouletteRound(
        result=result,
        total_stake_grosz=total_stake,
        gross_payout_grosz=payout,
        net_result_grosz=payout - total_stake,
    )


def play_roulette(
    wallet: WalletPort,
    *,
    user_id: UUID,
    bets: tuple[RouletteBet, ...],
    idempotency_key: UUID,
) -> dict[str, object]:
    """Delegate balance checks and atomic settlement to the wallet adapter."""
    if not bets or len(bets) > MAX_BETS_PER_SPIN:
        raise ValueError("A spin must contain between 1 and 100 bets")

    for bet in bets:
        validate_bet(bet)

    total_stake = sum(bet.stake_grosz for bet in bets)
    if total_stake > MAX_TOTAL_STAKE_GROSZ:
        raise ValueError("Total stake exceeds the configured limit")

    def resolve() -> tuple[dict[str, object], int]:
        outcome = play_round(bets, result_generator=spin)
        public_result: dict[str, object] = {
            "rules_version": "european-v1",
            "result": outcome.result,
            "bets": [
                {
                    "kind": bet.kind,
                    "selection": bet.selection,
                    "stake_grosz": bet.stake_grosz,
                }
                for bet in bets
            ],
            "total_stake_grosz": outcome.total_stake_grosz,
            "gross_payout_grosz": outcome.gross_payout_grosz,
        }
        return public_result, outcome.gross_payout_grosz

    return wallet.settle_game(
        user_id=user_id,
        game="roulette",
        stake_grosz=total_stake,
        idempotency_key=idempotency_key,
        resolve=resolve,
    )
