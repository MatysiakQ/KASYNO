import random

from app.modules.slots.engine import evaluate, spin
from app.modules.slots.paytables import SLOT_CLASSIC_V1, theoretical_rtp


def test_empirical_rtp_converges_to_theoretical_rtp():
    rng = random.Random(20261209)
    randbelow = rng.randrange
    rounds = 100_000
    stake = 100
    returned = 0
    for _ in range(rounds):
        grid = spin(SLOT_CLASSIC_V1, randbelow=randbelow)
        returned += evaluate(grid, stake, SLOT_CLASSIC_V1)
    observed = returned / (rounds * stake)
    assert abs(observed - float(theoretical_rtp(SLOT_CLASSIC_V1))) < 0.015
