from app.modules.slots.engine import evaluate, spin
from app.modules.slots.paytables import SLOT_CLASSIC_V1


def test_spin_is_3_by_3_and_uses_known_symbols():
    grid = spin(randbelow=lambda n: 0)
    assert len(grid) == 3
    assert all(len(row) == 3 for row in grid)
    assert all(cell == "cherry" for row in grid for cell in row)


def test_only_middle_payline_is_evaluated():
    grid = (
        ("seven", "seven", "seven"),
        ("cherry", "lemon", "bell"),
        ("bell", "bell", "bell"),
    )
    assert evaluate(grid, 100, SLOT_CLASSIC_V1) == 0


def test_middle_line_payout_is_gross_and_includes_stake():
    grid = (
        ("cherry", "lemon", "bell"),
        ("seven", "seven", "seven"),
        ("cherry", "cherry", "lemon"),
    )
    assert evaluate(grid, 100, SLOT_CLASSIC_V1) == 2_000
