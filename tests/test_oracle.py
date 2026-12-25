"""SC10: the oracle returns the frozen answers in docs/spec.md."""

import pytest

from oracle import best_design


@pytest.mark.parametrize("lc1, lc2, n0, n90, vf, mass", [
    ((600, 200), (200, 500), 5, 4, 0.33, 14258.7),
    ((1000, 100), (100, 300), 10, 2, 0.33, 19011.6),
    ((300, 300), (300, 300), 2, 2, 0.31, 6642.2),
])
def test_sc10_oracle(lc1, lc2, n0, n90, vf, mass):
    b = best_design(lc1, lc2)
    assert (b["n0"], b["n90"], b["vf"]) == (n0, n90, vf)
    assert b["mass_g_m2"] == pytest.approx(mass, abs=0.1)
