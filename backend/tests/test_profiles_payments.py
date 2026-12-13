import uuid

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.payments.models import PaymentTransaction
from app.modules.profile.models import UserProfile
from app.modules.users.schemas import Credentials
from app.modules.users.service import register
from app.modules.wallet.models import TransactionType, WalletTransaction


def make_user(db: Session) -> uuid.UUID:
    return register(db, Credentials(email="kacper@example.com", password="long-enough-pass")).id


def test_profile_belongs_to_user(db: Session) -> None:
    user_id = make_user(db)
    db.add(UserProfile(user_id=user_id, display_name="Kacper"))
    db.commit()
    profile = db.get(UserProfile, user_id)
    assert profile is not None and profile.display_name == "Kacper" and profile.phone is None


def test_payment_defaults_and_constraints(db: Session) -> None:
    user_id = make_user(db)
    payment = PaymentTransaction(
        user_id=user_id, provider="test", idempotency_key=uuid.uuid4(), amount_grosz=1_000
    )
    db.add(payment)
    db.commit()
    assert (payment.currency, payment.status) == ("PLN", "pending")

    for bad in ({"amount_grosz": 0}, {"currency": "EUR"}, {"status": "lost"}):
        fields = {"amount_grosz": 1_000} | bad
        db.add(
            PaymentTransaction(
                user_id=user_id, provider="test", idempotency_key=uuid.uuid4(), **fields
            )
        )
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_deposit_is_an_allowed_ledger_type(db: Session) -> None:
    user_id = make_user(db)
    db.add(
        WalletTransaction(
            user_id=user_id,
            type=TransactionType.DEPOSIT,
            amount_grosz=500,
            balance_after_grosz=500,
            operation_id=uuid.uuid4(),
        )
    )
    db.commit()
