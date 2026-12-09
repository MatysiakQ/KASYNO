"""Cryptographically secure result generation for European roulette."""
from __future__ import annotations

import secrets


POCKET_COUNT = 37


def spin() -> int:
    """Return one uniformly selected European roulette pocket (0 through 36)."""
    return secrets.randbelow(POCKET_COUNT)
