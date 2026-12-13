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
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


def _now() -> datetime:
    return datetime.now(UTC)


class PaymentStatus(enum.StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


PAYMENT_STATUSES = ", ".join(f"'{status.value}'" for status in PaymentStatus)


class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"
    __table_args__ = (
        CheckConstraint(
            "amount_grosz > 0",
            name="ck_payment_transactions_amount_positive",
        ),
        CheckConstraint(
            "currency = 'PLN'",
            name="ck_payment_transactions_currency_pln",
        ),
        CheckConstraint(
            f"status IN ({PAYMENT_STATUSES})",
            name="ck_payment_transactions_status",
        ),
        UniqueConstraint(
            "provider",
            "provider_transaction_id",
            name="uq_payment_provider_transaction",
        ),
        Index(
            "ix_payment_transactions_user_id_created_at",
            "user_id",
            "created_at",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
    )
    provider: Mapped[str] = mapped_column(String(64))
    provider_transaction_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )
    idempotency_key: Mapped[uuid.UUID] = mapped_column(
        unique=True,
    )
    amount_grosz: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(
        String(3),
        default="PLN",
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default=PaymentStatus.PENDING,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=_now,
        onupdate=_now,
    )
    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
