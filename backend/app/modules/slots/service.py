"""Wallet-bound slot application service; persistence remains the wallet's job."""

from __future__ import annotations

from uuid import UUID

from app.modules.games.wallet_port import WalletPort
from app.modules.slots.engine import evaluate, spin
from app.modules.slots.paytables import SLOT_CLASSIC_V1, SlotPaytable

MIN_STAKE_GROSZ = 20  # 0.20 PLN
MAX_STAKE_GROSZ = 10_000_000  # 100,000.00 PLN (project's provisional ceiling)


def play_slot(
    wallet: WalletPort,
    *,
    user_id: UUID,
    stake_grosz: int,
    idempotency_key: UUID,
    paytable: SlotPaytable = SLOT_CLASSIC_V1,
) -> dict[str, object]:
    if (
        type(stake_grosz) is not int
        or not MIN_STAKE_GROSZ <= stake_grosz <= MAX_STAKE_GROSZ
    ):
        raise ValueError("Stake is outside the configured slot limits")
    paytable.validate()

    def resolve() -> tuple[dict[str, object], int]:
        grid = spin(paytable)
        payout = evaluate(grid, stake_grosz, paytable)
        result: dict[str, object] = {
            "machine_id": paytable.machine_id,
            "paytable_version": paytable.version,
            "grid": [list(row) for row in grid],
            "payline": "middle",
            "stake_grosz": stake_grosz,
            "gross_payout_grosz": payout,
        }
        return result, payout

    return wallet.settle_game(
        user_id=user_id,
        game="slots",
        stake_grosz=stake_grosz,
        idempotency_key=idempotency_key,
        resolve=resolve,
    )
