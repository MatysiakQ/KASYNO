from uuid import uuid4

import pytest

from app.modules.roulette.payouts import RouletteBet
from app.modules.roulette.service import (
    MAX_TOTAL_STAKE_GROSZ,
    play_roulette,
    play_round,
)


def test_play_round_validates_bets_before_generating_result():
    called = False

    def draw():
        nonlocal called
        called = True
        return 7

    with pytest.raises(ValueError):
        play_round((RouletteBet("corner", (3, 4, 6, 7), 100),), result_generator=draw)

    assert called is False


def test_play_round_returns_result_and_gross_and_net_amounts():
    outcome = play_round(
        (
            RouletteBet("straight", (7,), 100),
            RouletteBet("red_black", "red", 50),
        ),
        result_generator=lambda: 7,
    )

    assert outcome.result == 7
    assert outcome.total_stake_grosz == 150
    assert outcome.gross_payout_grosz == 3_700
    assert outcome.net_result_grosz == 3_550


def test_play_round_losing_all_bets_has_negative_net_result():
    outcome = play_round(
        (RouletteBet("straight", (7,), 100),),
        result_generator=lambda: 8,
    )

    assert outcome.gross_payout_grosz == 0
    assert outcome.net_result_grosz == -100


def test_play_round_rejects_empty_bets_without_drawing():
    with pytest.raises(ValueError, match="at least one bet"):
        play_round((), result_generator=lambda: 7)


@pytest.mark.parametrize("result", [-1, 37, True])
def test_play_round_rejects_invalid_generated_result(result):
    with pytest.raises(ValueError):
        play_round(
            (RouletteBet("straight", (7,), 100),),
            result_generator=lambda: result,
        )


class FakeWallet:
    def __init__(self):
        self.calls = None

    def settle_game(self, *, user_id, game, stake_grosz, idempotency_key, resolve):
        result, payout = resolve()
        self.calls = {
            "user_id": user_id,
            "game": game,
            "stake_grosz": stake_grosz,
            "idempotency_key": idempotency_key,
            "payout": payout,
        }
        return result


def test_play_roulette_delegates_settlement_to_wallet(monkeypatch):
    wallet = FakeWallet()
    user_id, key = uuid4(), uuid4()
    monkeypatch.setattr("app.modules.roulette.service.spin", lambda: 17)
    result = play_roulette(
        wallet,
        user_id=user_id,
        bets=(RouletteBet("straight", (17,), 100),),
        idempotency_key=key,
    )
    assert wallet.calls == {
        "user_id": user_id,
        "game": "roulette",
        "stake_grosz": 100,
        "idempotency_key": key,
        "payout": 3600,
    }
    assert result["rules_version"] == "european-v1"
    assert result["result"] == 17
    assert result["gross_payout_grosz"] == 3600


@pytest.mark.parametrize(
    "bets",
    [
        (),
        (RouletteBet("straight", (37,), 100),),
        (RouletteBet("straight", (1,), MAX_TOTAL_STAKE_GROSZ + 1),),
    ],
)
def test_invalid_or_over_limit_bets_are_rejected_before_wallet(bets):
    wallet = FakeWallet()
    with pytest.raises(ValueError):
        play_roulette(wallet, user_id=uuid4(), bets=bets, idempotency_key=uuid4())
    assert wallet.calls is None


def test_wallet_failure_is_propagated():
    class InsufficientFundsWallet:
        def settle_game(self, **kwargs):
            raise RuntimeError("insufficient funds")

    with pytest.raises(RuntimeError, match="insufficient funds"):
        play_roulette(
            InsufficientFundsWallet(),
            user_id=uuid4(),
            bets=(RouletteBet("straight", (17,), 100),),
            idempotency_key=uuid4(),
        )


def test_insufficient_funds_wallet_rejects_before_rng(monkeypatch):
    called = False

    def draw():
        nonlocal called
        called = True
        return 17

    class InsufficientFundsWallet:
        def settle_game(self, **kwargs):
            raise RuntimeError("insufficient funds")

    monkeypatch.setattr("app.modules.roulette.service.spin", draw)
    with pytest.raises(RuntimeError, match="insufficient funds"):
        play_roulette(
            InsufficientFundsWallet(),
            user_id=uuid4(),
            bets=(RouletteBet("straight", (17,), 100),),
            idempotency_key=uuid4(),
        )
    assert called is False
