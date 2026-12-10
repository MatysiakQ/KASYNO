"""Wallet: the only place where a balance changes.

Every change locks the user's ``wallets`` row (``SELECT ... FOR UPDATE``), writes ledger
entries with the balance after the operation and commits once. Concurrent requests of the
same user are therefore serialized and the database CHECK keeps the balance >= 0.
"""

import json
import uuid
from collections.abc import Callable
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.modules.games.wallet_port import (
    DuplicateGameRequest,
    GameResolution,
    InsufficientFunds,
)
from app.modules.wallet.models import GameRound, TransactionType, Wallet, WalletTransaction

MAX_GAME_NAME_LENGTH = 32


class WalletNotFound(Exception):
    """The user has no wallet (should not happen for users created via registration)."""


def open_wallet(db: Session, user_id: uuid.UUID) -> Wallet:
    """Add a wallet for a new user to the current transaction. The caller commits."""
    starting = get_settings().starting_balance_grosz
    wallet = Wallet(user_id=user_id, balance_grosz=starting)
    db.add(wallet)
    if starting > 0:
        db.flush()  # the ledger row references the wallet
        db.add(
            WalletTransaction(
                user_id=user_id,
                type=TransactionType.SIGNUP_BONUS,
                amount_grosz=starting,
                balance_after_grosz=starting,
                operation_id=uuid.uuid4(),
            )
        )
    return wallet


def get_balance(db: Session, user_id: uuid.UUID) -> int:
    balance = db.scalar(select(Wallet.balance_grosz).where(Wallet.user_id == user_id))
    if balance is None:
        raise WalletNotFound
    return balance


def list_transactions(
    db: Session, user_id: uuid.UUID, *, limit: int, offset: int
) -> list[WalletTransaction]:
    return list(
        db.scalars(
            select(WalletTransaction)
            .where(WalletTransaction.user_id == user_id)
            .order_by(WalletTransaction.created_at.desc(), WalletTransaction.id)
            .limit(limit)
            .offset(offset)
        )
    )


def round_response(game_round: GameRound) -> dict[str, object]:
    """Round contract from the wiki (Architektura-I-Bezpieczenstwo)."""
    created_at = game_round.created_at
    if created_at.tzinfo is None:  # SQLite (unit tests) drops the zone; stored value is UTC
        created_at = created_at.replace(tzinfo=UTC)
    return {
        "roundId": str(game_round.id),
        "game": game_round.game,
        "bet": game_round.stake_grosz,
        "result": game_round.result,
        "payout": game_round.payout_grosz,
        "balance": game_round.balance_after_grosz,
        "createdAt": created_at.isoformat(),
    }


class SqlWallet:
    """``WalletPort`` implementation on PostgreSQL. One instance per request/session."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def _lock(self, user_id: uuid.UUID) -> Wallet:
        wallet = self.db.scalar(
            select(Wallet)
            .where(Wallet.user_id == user_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        if wallet is None:
            raise WalletNotFound
        return wallet

    def settle_game(
        self,
        *,
        user_id: uuid.UUID,
        game: str,
        stake_grosz: int,
        idempotency_key: uuid.UUID,
        resolve: Callable[[], GameResolution],
    ) -> dict[str, object]:
        if not game or len(game) > MAX_GAME_NAME_LENGTH:
            raise ValueError("Invalid game name")
        if isinstance(stake_grosz, bool) or not isinstance(stake_grosz, int) or stake_grosz <= 0:
            raise ValueError("Stake must be a positive integer amount in grosz")
        try:
            wallet = self._lock(user_id)

            previous = self.db.scalar(
                select(GameRound).where(
                    GameRound.user_id == user_id, GameRound.idempotency_key == idempotency_key
                )
            )
            if previous is not None:
                if previous.game != game or previous.stake_grosz != stake_grosz:
                    raise DuplicateGameRequest  # key reused for a different request
                replay = round_response(previous)  # retry: same answer, no charge, no draw
                self.db.rollback()
                return replay

            if wallet.balance_grosz < stake_grosz:
                raise InsufficientFunds

            result, payout = resolve()
            if isinstance(payout, bool) or not isinstance(payout, int) or payout < 0:
                raise ValueError("Resolver returned an invalid payout")
            result = json.loads(json.dumps(result))  # must be storable as JSON

            now = datetime.now(UTC)
            operation_id = uuid.uuid4()
            after_stake = wallet.balance_grosz - stake_grosz
            balance = after_stake + payout
            entries = [
                WalletTransaction(
                    user_id=user_id,
                    type=TransactionType.GAME_STAKE,
                    amount_grosz=-stake_grosz,
                    balance_after_grosz=after_stake,
                    operation_id=operation_id,
                    created_at=now,
                )
            ]
            if payout > 0:
                entries.append(
                    WalletTransaction(
                        user_id=user_id,
                        type=TransactionType.GAME_PAYOUT,
                        amount_grosz=payout,
                        balance_after_grosz=balance,
                        operation_id=operation_id,
                        created_at=now,
                    )
                )
            game_round = GameRound(
                id=operation_id,
                user_id=user_id,
                game=game,
                idempotency_key=idempotency_key,
                stake_grosz=stake_grosz,
                payout_grosz=payout,
                balance_after_grosz=balance,
                result=result,
                created_at=now,
            )
            wallet.balance_grosz = balance
            wallet.updated_at = now
            self.db.add_all([*entries, game_round])
            self.db.commit()
            return round_response(game_round)
        except BaseException:
            self.db.rollback()
            raise
