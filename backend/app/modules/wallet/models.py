import enum
import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
)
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
    __tablename__ = "wallets"
    __table_args__ = (
        CheckConstraint(
            "balance_grosz >= 0",
            name="ck_wallets_balance_non_negative",
        ),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    balance_grosz: Mapped[int] = mapped_column(BigInteger, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
    )


class WalletTransaction(Base):
    __tablename__ = "wallet_transactions"
    __table_args__ = (
        CheckConstraint(
            f"type IN ({TRANSACTION_TYPES})",
            name="ck_wallet_transactions_type",
        ),
        CheckConstraint(
            "amount_grosz <> 0",
            name="ck_wallet_transactions_amount_non_zero",
        ),
        CheckConstraint(
            "balance_after_grosz >= 0",
            name="ck_wallet_transactions_balance_non_negative",
        ),
        Index(
            "ix_wallet_transactions_user_id_created_at",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("wallets.user_id", ondelete="CASCADE"),
    )
    type: Mapped[str] = mapped_column(String(32))
    amount_grosz: Mapped[int] = mapped_column(BigInteger)
    balance_after_grosz: Mapped[int] = mapped_column(BigInteger)
    operation_id: Mapped[uuid.UUID] = mapped_column(index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
    )
