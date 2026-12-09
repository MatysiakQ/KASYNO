import pytest

from app.modules.roulette.payouts import RouletteBet
from app.modules.roulette.service import play_round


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
