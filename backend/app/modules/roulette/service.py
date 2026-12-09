"""Wallet-bound application service for European roulette."""
from __future__ import annotations

from uuid import UUID

from app.modules.games.wallet_port import WalletPort
from app.modules.roulette.engine import spin
from app.modules.roulette.payouts import RouletteBet, gross_payout, validate_bet

MAX_BETS_PER_SPIN = 100
MAX_TOTAL_STAKE_GROSZ = 10_000_000  # provisional ceiling; confirm with product owner


def play_roulette(
    wallet: WalletPort,
    *,
    user_id: UUID,
    bets: tuple[RouletteBet, ...],
    idempotency_key: UUID,
) -> dict[str, object]:
    """Delegate balance checks and atomic settlement to the wallet adapter.

    All bets and limits are validated before the wallet is called. The wallet
    contract requires checking available funds before invoking resolve().
    """
    if not bets or len(bets) > MAX_BETS_PER_SPIN:
        raise ValueError("A spin must contain between 1 and 100 bets")

    for bet in bets:
        validate_bet(bet)

    total_stake = sum(bet.stake_grosz for bet in bets)
    if total_stake > MAX_TOTAL_STAKE_GROSZ:
        raise ValueError("Total stake exceeds the configured limit")

    def resolve() -> tuple[dict[str, object], int]:
        result = spin()
        payout = gross_payout(bets, result)
        public_result: dict[str, object] = {
            "rules_version": "european-v1",
            "result": result,
            "bets": [
                {
                    "kind": bet.kind,
                    "selection": bet.selection,
                    "stake_grosz": bet.stake_grosz,
                }
                for bet in bets
            ],
            "total_stake_grosz": total_stake,
            "gross_payout_grosz": payout,
        }
        return public_result, payout

    return wallet.settle_game(
        user_id=user_id,
        game="roulette",
        stake_grosz=total_stake,
        idempotency_key=idempotency_key,
        resolve=resolve,
    )
