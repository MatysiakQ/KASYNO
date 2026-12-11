import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    JSON,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

def _now() -> datetime:
    return datetime.now(UTC)

class GameRound(Base):
    __tablename__ = "game_rounds"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "idempotency_key",
            name="uq_game_rounds_user_idempotency",
        ),
        CheckConstraint(
            "stake_grosz > 0",
            name="ck_game_rounds_stake_positive",
        ),
        CheckConstraint(
            "payout_grosz >= 0",
            name="ck_game_rounds_payout_non_negative",
        ),
        Index(
            "ix_game_rounds_user_id_created_at",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("wallets.user_id", ondelete="CASCADE"),
    )
    game: Mapped[str] = mapped_column(String(32))
    idempotency_key: Mapped[uuid.UUID]
    stake_grosz: Mapped[int] = mapped_column(BigInteger)
    payout_grosz: Mapped[int] = mapped_column(BigInteger)
    balance_after_grosz: Mapped[int] = mapped_column(BigInteger)
    result: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
    )

