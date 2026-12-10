from uuid import uuid4

import pytest

from app.modules.slots.paytables import SLOT_CLASSIC_V1
from app.modules.slots.service import MAX_STAKE_GROSZ, MIN_STAKE_GROSZ, play_slot


class FakeWallet:
    def __init__(self) -> None:
        self.calls: dict[str, object] | None = None

    def settle_game(
        self,
        *,
        user_id,
        game,
        stake_grosz,
        idempotency_key,
        resolve,
    ):
        result, payout = resolve()
        self.calls = {
            "user_id": user_id,
            "game": game,
            "stake_grosz": stake_grosz,
            "idempotency_key": idempotency_key,
            "payout": payout,
        }
        return result


def test_play_slot_delegates_settlement_to_wallet():
    wallet = FakeWallet()
    user_id = uuid4()
    key = uuid4()

    result = play_slot(
        wallet,
        user_id=user_id,
        stake_grosz=MIN_STAKE_GROSZ,
        idempotency_key=key,
    )

    assert wallet.calls is not None
    assert wallet.calls["user_id"] == user_id
    assert wallet.calls["game"] == "slots"
    assert wallet.calls["stake_grosz"] == MIN_STAKE_GROSZ
    assert wallet.calls["idempotency_key"] == key
    assert result["machine_id"] == "classic-3x3"
    assert result["paytable_version"] == 1
    assert result["payline"] == "middle"
    assert result["stake_grosz"] == MIN_STAKE_GROSZ
    assert isinstance(result["gross_payout_grosz"], int)


@pytest.mark.parametrize("stake", [MIN_STAKE_GROSZ - 1, MAX_STAKE_GROSZ + 1, 0, -1])
def test_play_slot_rejects_stake_outside_limits(stake: int):
    wallet = FakeWallet()

    with pytest.raises(ValueError):
        play_slot(wallet, user_id=uuid4(), stake_grosz=stake, idempotency_key=uuid4())

    assert wallet.calls is None


def test_play_slot_rejects_non_integer_stakes_before_wallet():
    wallet = FakeWallet()
    for stake in (True, 20.0):
        with pytest.raises(ValueError):
            play_slot(
                wallet,
                user_id=uuid4(),
                stake_grosz=stake,
                idempotency_key=uuid4(),
            )
    assert wallet.calls is None


def test_insufficient_funds_prevents_slot_rng(monkeypatch):
    called = False

    def draw(paytable):
        nonlocal called
        called = True
        return (("cherry", "cherry", "cherry"),) * 3

    class InsufficientFundsWallet:
        def settle_game(self, **kwargs):
            raise RuntimeError("insufficient funds")

    monkeypatch.setattr("app.modules.slots.service.spin", draw)
    with pytest.raises(RuntimeError, match="insufficient funds"):
        play_slot(
            InsufficientFundsWallet(),
            user_id=uuid4(),
            stake_grosz=MIN_STAKE_GROSZ,
            idempotency_key=uuid4(),
        )
    assert called is False


def test_invalid_paytable_is_rejected_before_wallet():
    from dataclasses import replace

    wallet = FakeWallet()
    invalid = replace(SLOT_CLASSIC_V1, version=0)
    with pytest.raises(ValueError):
        play_slot(
            wallet,
            user_id=uuid4(),
            stake_grosz=MIN_STAKE_GROSZ,
            idempotency_key=uuid4(),
            paytable=invalid,
        )
    assert wallet.calls is None
