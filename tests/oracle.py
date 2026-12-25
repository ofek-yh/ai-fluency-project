"""Oracle: checks all 16,400 designs with the ground and returns the lightest compliant one (spec SC10).

Compliant = feasible in both load cases and obeys rule R1 (at least 10 % of the plies in each direction).
Ties: lowest utilisation, then fewer 90-degree plies, then lower Vf.
The stiffness matrix of each design is computed once with the ground (composipy) and cached,
so a whole sweep takes a few seconds.
"""

from functools import lru_cache

import numpy as np

from ground import SF, abd_matrix, ply_properties

N_RANGE = range(1, 21)
VF_GRID = [round(0.30 + 0.01 * i, 2) for i in range(41)]


@lru_cache(maxsize=None)
def _designs():
    """Every design as arrays: n0, n90, vf, the A matrix (3x3), cracking limit and areal mass."""
    rows = []
    for vf in VF_GRID:
        p = ply_properties(vf)
        for n0 in N_RANGE:
            for n90 in N_RANGE:
                A = abd_matrix([0] * n0 + [90] * n90, vf)[:3, :3]
                mass = 2 * (n0 + n90) * p["t_mm"] * p["rho"] * 1000
                rows.append((n0, n90, vf, A[0, 0], A[0, 1], A[1, 1], p["crack_limit"], mass))
    return np.array(rows)


def _utilisation(d, load):
    nx, ny = load
    a11, a12, a22, lim = d[:, 3], d[:, 4], d[:, 5], d[:, 6]
    det = a11 * a22 - a12 ** 2
    ex = (a22 * nx - a12 * ny) / det
    ey = (a11 * ny - a12 * nx) / det
    return SF * np.maximum(np.maximum(ex, ey), 0) / lim


def best_design(lc1, lc2):
    """The lightest compliant design for two load cases, or None if no design is compliant."""
    d = _designs()
    n0, n90, vf, mass = d[:, 0], d[:, 1], d[:, 2], d[:, 7]
    util = np.maximum(_utilisation(d, lc1), _utilisation(d, lc2))
    ok = (util <= 1) & (np.minimum(n0, n90) / (n0 + n90) >= 0.10)
    if not ok.any():
        return None
    best = mass[ok].min()
    idx = [i for i in np.where(ok & (mass <= best + 1e-6))[0]]
    i = min(idx, key=lambda k: (round(util[k], 9), n90[k], vf[k]))
    return {"n0": int(n0[i]), "n90": int(n90[i]), "vf": float(vf[i]),
            "mass_g_m2": float(mass[i]), "util": float(util[i])}
