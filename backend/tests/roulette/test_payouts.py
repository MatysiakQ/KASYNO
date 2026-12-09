import pytest

from app.modules.roulette.payouts import RouletteBet, gross_payout, validate_bet


@pytest.mark.parametrize(
    ("bet", "number", "expected"),
    [
        (RouletteBet("straight", (17,), 100), 17, 3_600),
        (RouletteBet("split", (1, 2), 100), 2, 1_800),
        (RouletteBet("split", (0, 3), 100), 3, 1_800),
        (RouletteBet("street", (1, 2, 3), 100), 3, 1_200),
        (RouletteBet("street", (0, 2, 3), 100), 0, 1_200),
        (RouletteBet("corner", (1, 2, 4, 5), 100), 4, 900),
        (RouletteBet("six_line", (1, 2, 3, 4, 5, 6), 100), 6, 600),
        (RouletteBet("dozen", "2", 100), 18, 300),
        (RouletteBet("column", "1", 100), 4, 300),
        (RouletteBet("red_black", "red", 100), 1, 200),
        (RouletteBet("odd_even", "even", 100), 2, 200),
        (RouletteBet("low_high", "high", 100), 36, 200),
    ],
)
def test_winning_gross_payout_includes_stake(bet, number, expected):
    assert gross_payout((bet,), number) == expected


@pytest.mark.parametrize(
    ("bet", "result"),
    [
        (RouletteBet("red_black", "red", 100), 0),
        (RouletteBet("odd_even", "even", 100), 0),
        (RouletteBet("low_high", "low", 100), 0),
        (RouletteBet("dozen", "1", 100), 0),
        (RouletteBet("column", "1", 100), 0),
    ],
)
def test_zero_loses_outside_dozen_and_column_bets(bet, result):
    assert gross_payout((bet,), result) == 0


@pytest.mark.parametrize(
    "bet",
    [
        RouletteBet("split", (1, 36), 100),
        RouletteBet("split", (1, 1), 100),
        RouletteBet("street", (1, 2, 4), 100),
        RouletteBet("corner", (2, 3, 5, 6), 100),
        RouletteBet("corner", (1, 2, 3, 4), 100),
        RouletteBet("six_line", (1, 2, 3, 4, 5, 7), 100),
        RouletteBet("straight", (37,), 100),
        RouletteBet("dozen", "4", 100),
        RouletteBet("column", "0", 100),
        RouletteBet("red_black", "green", 100),
        RouletteBet("odd_even", "odd", 0),
        RouletteBet("low_high", "low", -1),
        RouletteBet("straight", (True,), 100),
    ],
)
def test_invalid_bets_are_rejected(bet):
    with pytest.raises(ValueError):
        validate_bet(bet)


def test_unknown_bet_type_is_rejected():
    with pytest.raises(ValueError, match="Unsupported bet type"):
        validate_bet(RouletteBet("unknown", "x", 100))


@pytest.mark.parametrize("result", [-1, 37, True, 1.5])
def test_invalid_spin_result_is_rejected(result):
    with pytest.raises(ValueError):
        gross_payout((), result)


def test_multiple_winning_bets_are_summed():
    bets = (
        RouletteBet("straight", (7,), 100),
        RouletteBet("red_black", "red", 50),
    )
    assert gross_payout(bets, 7) == 3_600 + 100


def test_losing_bet_returns_zero():
    assert gross_payout((RouletteBet("straight", (7,), 100),), 8) == 0


@pytest.mark.parametrize(
    ("bet", "number"),
    [
        (RouletteBet("corner", (1, 2, 4, 5), 100), 5),
        (RouletteBet("corner", (2, 3, 5, 6), 100), 6),
        (RouletteBet("corner", (32, 33, 35, 36), 100), 35),
    ],
)
def test_all_corner_columns_are_valid_and_pay(bet, number):
    assert gross_payout((bet,), number) == 900


def test_corner_cannot_wrap_across_a_row_boundary():
    with pytest.raises(ValueError):
        validate_bet(RouletteBet("corner", (3, 4, 6, 7), 100))


def test_all_generated_split_layouts_are_accepted():
    from app.modules.roulette.payouts import SPLITS

    for numbers in SPLITS:
        validate_bet(RouletteBet("split", tuple(sorted(numbers)), 1))


def test_all_generated_street_layouts_are_accepted():
    from app.modules.roulette.payouts import STREETS

    for numbers in STREETS:
        validate_bet(RouletteBet("street", tuple(sorted(numbers)), 1))


def test_all_generated_corner_layouts_are_accepted():
    from app.modules.roulette.payouts import CORNERS

    for numbers in CORNERS:
        validate_bet(RouletteBet("corner", tuple(sorted(numbers)), 1))


def test_all_generated_six_line_layouts_are_accepted():
    from app.modules.roulette.payouts import SIX_LINES

    for numbers in SIX_LINES:
        validate_bet(RouletteBet("six_line", tuple(sorted(numbers)), 1))



def test_european_wheel_order_contains_each_pocket_once():
    from app.modules.roulette.payouts import WHEEL_ORDER

    assert len(WHEEL_ORDER) == 37
    assert set(WHEEL_ORDER) == set(range(37))
