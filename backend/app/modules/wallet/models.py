import enum
import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _now() -> datetime:
    return datetime.now(UTC)


class TransactionType(enum.StrEnum):
    SIGNUP_BONUS = "signup_bonus"
    GAME_STAKE = "game_stake"
    GAME_PAYOUT = "game_payout"
    DEPOSIT = "deposit"


TRANSACTION_TYPES = ", ".join(f"'{t.value}'" for t in TransactionType)


class Wallet(Base):
    """Current balance. The only row that is locked while money moves."""

    __tablename__ = "wallets"
    __table_args__ = (
        CheckConstraint("balance_grosz >= 0", name="ck_wallets_balance_non_negative"),
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    balance_grosz: Mapped[int] = mapped_column(BigInteger, default=0)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class WalletTransaction(Base):
    """Append-only ledger. Sum of amounts per user equals the wallet balance."""

    __tablename__ = "wallet_transactions"
    __table_args__ = (
        CheckConstraint(f"type IN ({TRANSACTION_TYPES})", name="ck_wallet_transactions_type"),
        CheckConstraint("amount_grosz <> 0", name="ck_wallet_transactions_amount_non_zero"),
        CheckConstraint(
            "balance_after_grosz >= 0", name="ck_wallet_transactions_balance_non_negative"
        ),
        Index("ix_wallet_transactions_user_id_created_at", "user_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("wallets.user_id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(32))
    amount_grosz: Mapped[int] = mapped_column(BigInteger)
    balance_after_grosz: Mapped[int] = mapped_column(BigInteger)
    # Groups the transactions of one operation, e.g. stake + payout of a game round.
    operation_id: Mapped[uuid.UUID] = mapped_column(index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class GameRound(Base):
    """Settled game round; the idempotency key makes retries replay instead of re-play."""

    __tablename__ = "game_rounds"
    __table_args__ = (
        UniqueConstraint("user_id", "idempotency_key", name="uq_game_rounds_user_idempotency"),
        CheckConstraint("stake_grosz > 0", name="ck_game_rounds_stake_positive"),
        CheckConstraint("payout_grosz >= 0", name="ck_game_rounds_payout_non_negative"),
        Index("ix_game_rounds_user_id_created_at", "user_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("wallets.user_id", ondelete="CASCADE"))
    game: Mapped[str] = mapped_column(String(32))
    idempotency_key: Mapped[uuid.UUID]
    stake_grosz: Mapped[int] = mapped_column(BigInteger)
    payout_grosz: Mapped[int] = mapped_column(BigInteger)
    balance_after_grosz: Mapped[int] = mapped_column(BigInteger)
    result: Mapped[dict[str, object]] = mapped_column(JSON().with_variant(JSONB(), "postgresql"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
