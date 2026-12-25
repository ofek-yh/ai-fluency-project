"""Ground tests: one or more tests per success criterion in docs/spec.md (SC1-SC9).

Written from the spec, before ground.py exists. The ground must give:
  SF = 2.0                                (the safety factor, used by tests/oracle.py)
  ply_properties(vf)                      -> dict: E1, E2, G12 (MPa), nu12, t_mm, crack_limit (strain), rho (g/cm3)
  abd_matrix(half_stack, vf, nu12=None)   -> 6x6 numpy array [A B; B D] from composipy (N/mm, N, N*mm),
                                             for the mirror-symmetric panel half_stack + reversed(half_stack)
  evaluate(n0, n90, vf, lc1, lc2)         -> dict with
        "cases": [ {"ex", "ey", "util", "fibre_util"} for LC1, LC2 ],
        "governing": {"load_case": 1 or 2, "direction": "x" or "y", "ply_group": "0" or "90", "mode": ...},
        "feasible": bool, "mass_g_m2": float, "thickness_mm": float
Strains are fractions (0.003123 = 0.3123 %).
"""

import numpy as np
import pytest

from ground import abd_matrix, evaluate, ply_properties

GOOD = dict(n0=6, n90=4, vf=0.35, lc1=(600, 200), lc2=(200, 500))


def strains(abd, nx, ny):
    """In-plane strains (ex, ey) of a panel under loads Nx, Ny (N/mm), no bending."""
    eps = np.linalg.solve(abd, [nx, ny, 0, 0, 0, 0])
    return eps[0], eps[1]


def worst_strain(result):
    return max(max(c["ex"], c["ey"]) for c in result["cases"])


# SC1: springs check -----------------------------------------------------------------------------------------------
@pytest.mark.parametrize("n0, n90, vf, nx, ny", [
    (6, 4, 0.35, 600, 200),
    (1, 20, 0.70, 0, 900),
    (12, 3, 0.52, 1500, 450),
])
def test_sc1_springs_check_with_nu12_zero(n0, n90, vf, nx, ny):
    p = ply_properties(vf)
    t = p["t_mm"]
    ex, ey = strains(abd_matrix([0] * n0 + [90] * n90, vf, nu12=0.0), nx, ny)
    assert ex == pytest.approx(nx / (2 * t * (n0 * p["E1"] + n90 * p["E2"])), rel=1e-9, abs=1e-15)
    assert ey == pytest.approx(ny / (2 * t * (n0 * p["E2"] + n90 * p["E1"])), rel=1e-9, abs=1e-15)


# SC2: no bending ----------------------------------------------------------------------------------------------------
def test_sc2_no_bending_coupling():
    abd = abd_matrix([0] * 6 + [90] * 4, 0.35)
    A, B = abd[:3, :3], abd[:3, 3:]
    t = ply_properties(0.35)["t_mm"]
    assert np.abs(B).max() < 1e-9 * np.abs(A).max() * t


def test_sc2_order_inside_a_half_does_not_matter():
    a = strains(abd_matrix([0] * 6 + [90] * 4, 0.35), 600, 200)
    b = strains(abd_matrix([90, 0] * 4 + [0, 0], 0.35), 600, 200)
    assert a == pytest.approx(b, rel=1e-9)


# SC3: validation against WWFE Test Case 12 (0/90/90/0, Vf 0.60), without the safety factor -------------------------
def test_sc3_tc12_validation():
    p = ply_properties(0.60)
    A = abd_matrix([0, 90], 0.60)[:3, :3]
    h = 4 * p["t_mm"]
    Ex = (A[0, 0] - A[0, 1] ** 2 / A[1, 1]) / h
    nuxy = A[0, 1] / A[1, 1]
    first_cracking = Ex * p["crack_limit"]
    assert p["t_mm"] == pytest.approx(0.26, abs=1e-3)
    assert Ex == pytest.approx(32000, rel=0.10)            # measured 32 GPa
    assert nuxy == pytest.approx(0.135, rel=0.10)          # measured 0.135
    assert first_cracking == pytest.approx(117.5, rel=0.10)  # measured 117.5 MPa


# SC4: ply properties at Vf 0.60 -------------------------------------------------------------------------------------
def test_sc4_ply_properties():
    p = ply_properties(0.60)
    assert p["E1"] == pytest.approx(45600, rel=0.01)
    assert p["E2"] == pytest.approx(16200, rel=0.001)


# SC5: refused inputs ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("change", [
    {"n0": 0}, {"n0": 21}, {"n90": 2.5}, {"n90": -1},
    {"vf": 0.29}, {"vf": 0.71}, {"vf": 0.355},
    {"lc1": (-1, 200)}, {"lc2": (float("nan"), 100)}, {"lc1": (600,)}, {"lc1": None}, {"lc2": (0, 0)},
])
def test_sc5_refused_inputs(change):
    with pytest.raises(ValueError):
        evaluate(**{**GOOD, **change})


# SC6: more plies, less strain ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("n0, n90, vf", [(6, 4, 0.35), (1, 1, 0.30), (10, 2, 0.60), (3, 15, 0.45)])
def test_sc6_more_plies_less_strain(n0, n90, vf):
    lc1, lc2 = (600, 200), (200, 500)
    base = worst_strain(evaluate(n0, n90, vf, lc1, lc2))
    assert worst_strain(evaluate(n0 + 1, n90, vf, lc1, lc2)) <= base
    assert worst_strain(evaluate(n0, n90 + 1, vf, lc1, lc2)) <= base


# SC7: the fibres never govern ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("lc1, lc2", [((1500, 450), (450, 1500)), ((600, 200), (200, 500)), ((1000, 100), (100, 300))])
def test_sc7_fibres_never_govern(lc1, lc2):
    for n0 in (1, 5, 10, 20):
        for n90 in (1, 5, 10, 20):
            for vf in (0.30, 0.45, 0.60, 0.70):
                r = evaluate(n0, n90, vf, lc1, lc2)
                assert r["governing"]["mode"] == "resin cracking"
                for c in r["cases"]:
                    if c["util"] <= 1:
                        assert c["fibre_util"] <= 0.29


# SC8: hand check (Ofek recomputes it in MATLAB) ---------------------------------------------------------------------
def test_sc8_hand_check():
    p = ply_properties(0.35)
    assert p["t_mm"] == pytest.approx(0.4457, abs=1e-4)
    assert p["E1"] == pytest.approx(28078, abs=1)
    assert p["E2"] == pytest.approx(8572, abs=1)
    assert p["nu12"] == pytest.approx(0.2975, abs=1e-4)
    assert p["crack_limit"] == pytest.approx(0.007051, abs=1e-6)

    r = evaluate(6, 4, 0.35, (600, 200), (600, 200))
    c = r["cases"][0]
    assert c["ex"] == pytest.approx(0.003123, abs=1e-6)
    assert c["ey"] == pytest.approx(0.000847, abs=1e-6)
    assert c["util"] == pytest.approx(0.886, abs=1e-3)
    assert r["governing"]["direction"] == "x"
    assert r["governing"]["ply_group"] == "90"   # pulled along x, the 90-degree plies are pulled across their threads
    assert r["feasible"] is True
    assert r["mass_g_m2"] == pytest.approx(15167.7, abs=0.1)
    assert r["thickness_mm"] == pytest.approx(8.914, abs=1e-3)


# SC9: the extremes --------------------------------------------------------------------------------------------------
def test_sc9_extremes():
    from oracle import best_design
    b = best_design((1500, 450), (450, 1500))
    assert (b["n0"], b["n90"], b["vf"]) == (11, 11, 0.30)
    assert b["mass_g_m2"] == pytest.approx(37454.6, abs=0.1)
    assert best_design((3000, 0), (0, 300)) is None
