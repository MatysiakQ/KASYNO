from unittest.mock import patch

import pytest

from app.modules.roulette import engine


def test_spin_uses_secure_randbelow_for_37_pockets():
    with patch("app.modules.roulette.engine.secrets.randbelow", return_value=17) as draw:
        assert engine.spin() == 17
    draw.assert_called_once_with(37)


@pytest.mark.parametrize("number", range(37))
def test_spin_can_return_every_european_pocket(number):
    with patch("app.modules.roulette.engine.secrets.randbelow", return_value=number):
        assert engine.spin() == number
