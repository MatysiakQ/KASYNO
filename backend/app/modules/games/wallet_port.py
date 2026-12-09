"""Narrow contract expected from the wallet module.

The wallet implementation is owned by the wallet task. It must execute the
resolver only after locking/checking the user's balance, and persist the debit,
credit and game result in one database transaction.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Protocol
from uuid import UUID

GameResolution = tuple[dict[str, object], int]  # public result, gross payout in grosz


class InsufficientFunds(Exception):
    """Raised by the wallet before the game resolver is called."""


class DuplicateGameRequest(Exception):
    """Raised when an idempotency key has already been processed."""


class WalletPort(Protocol):
    def settle_game(
        self,
        *,
        user_id: UUID,
        game: str,
        stake_grosz: int,
        idempotency_key: UUID,
        resolve: Callable[[], GameResolution],
    ) -> dict[str, object]:
        """Atomically check funds, invoke resolve, and settle the wallet.

        Contract:
        - insufficient balance MUST be detected before resolve() is called;
        - stake debit and gross payout credit MUST be atomic;
        - idempotency_key MUST prevent a second charge for the same request;
        - a failure MUST roll back the entire operation.
        """
        ...
