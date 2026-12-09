from dataclasses import replace

import pytest

from app.modules.slots.paytables import SLOT_CLASSIC_V1, theoretical_rtp


def test_v1_is_versioned_and_has_documented_rtp():
    assert SLOT_CLASSIC_V1.version == 1
    assert float(theoretical_rtp(SLOT_CLASSIC_V1)) == pytest.approx(0.946)


def test_invalid_paytable_is_rejected():
    invalid = replace(SLOT_CLASSIC_V1, version=0)
    with pytest.raises(ValueError):
        invalid.validate()
