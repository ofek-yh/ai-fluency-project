"""The ground: ply properties, laminate stiffness (composipy) and the cracking check. See docs/spec.md.

Units: N, mm, MPa. Loads in N/mm, strains as fractions, density in g/cm3, areal mass in g/m2.
"""

import math
from numbers import Real

import numpy as np
from composipy import LaminateProperty, OrthotropicMaterial

# Material values, fixed by docs/spec.md ("Material")
EF, NUF = 74000.0, 0.2                # glass fibre: MPa, -
EM, NUM, SIGMA_MU = 3350.0, 0.35, 80.0  # epoxy: MPa, -, MPa
RHO_F, RHO_M = 2.54, 1.25             # g/cm3
FIBRE_FAILURE_STRAIN = 0.02807
FIBRE_THICKNESS = 0.60 * 0.26         # mm of glass in every ply, so t = 0.156 / Vf
XI_E2, XI_G12 = 2.67, 1.0             # Halpin-Tsai
SF = 2.0

# Allowed inputs, fixed by docs/spec.md ("Boundary")
N_MIN, N_MAX = 1, 20
VF_MIN, VF_MAX = 0.30, 0.70


def _is_number(value):
    return isinstance(value, Real) and not isinstance(value, (bool, np.bool_)) and math.isfinite(value)


def _check_plies(name, value):
    if not _is_number(value) or value != int(value) or not N_MIN <= value <= N_MAX:
        raise ValueError(f"{name} = {value!r} is not allowed. "
                         f"Give {name} as a whole number of plies per half, from {N_MIN} to {N_MAX}.")
    return int(value)


def _check_vf(vf):
    # --- explain ---
    # 0.35 has no exact binary form, so "on the grid" means within 1e-9 of a multiple of 0.01.
    # The rounded value is returned, so 0.30 and 0.1 + 0.2 give the same design.
    # --- end explain ---
    if not _is_number(vf) or abs(vf - round(vf, 2)) > 1e-9 or not VF_MIN <= round(vf, 2) <= VF_MAX:
        raise ValueError(f"vf = {vf!r} is not allowed. "
                         f"Give vf as a fraction from {VF_MIN:.2f} to {VF_MAX:.2f} in steps of 0.01, for example 0.35.")
    return round(float(vf), 2)


def _check_load_case(name, load):
    try:
        nx, ny = load
    except (TypeError, ValueError):
        raise ValueError(f"{name} = {load!r} is not a pair of loads. "
                         f"Give {name} as (Nx, Ny) in N/mm, for example (600, 200).") from None
    for label, value in (("Nx", nx), ("Ny", ny)):
        if not _is_number(value) or value < 0:
            raise ValueError(f"{name} has {label} = {value!r}, which is not allowed. "
                             f"Give {label} as a finite number in N/mm, 0 or more (tension only).")
    if nx == 0 and ny == 0:
        raise ValueError(f"{name} has no load: Nx and Ny are both 0. Give at least one load above 0 N/mm.")
    return float(nx), float(ny)


def _halpin_tsai(fibre, matrix, xi, vf):
    eta = (fibre / matrix - 1) / (fibre / matrix + xi)
    return matrix * (1 + xi * eta * vf) / (1 - eta * vf)


def ply_properties(vf):
    """Properties of one ply: E1, E2, G12 (MPa), nu12, t_mm, crack_limit (strain), rho (g/cm3)."""
    vf = _check_vf(vf)
    vm = 1 - vf
    gf = EF / (2 * (1 + NUF))
    gm = EM / (2 * (1 + NUM))
    return {
        "E1": EF * vf + EM * vm,
        "E2": _halpin_tsai(EF, EM, XI_E2, vf),
        "G12": _halpin_tsai(gf, gm, XI_G12, vf),
        "nu12": NUF * vf + NUM * vm,
        "t_mm": FIBRE_THICKNESS / vf,
        "crack_limit": SIGMA_MU / EM * (1 - vf ** (1 / 3)),
        "rho": RHO_F * vf + RHO_M * vm,
    }


def abd_matrix(half_stack, vf, nu12=None):
    """6x6 matrix [A B; B D] from composipy, for the mirror-symmetric panel half_stack + reversed(half_stack).

    nu12 replaces the ply's own value; the springs check (SC1) uses nu12 = 0.
    """
    half = list(half_stack)
    if not half or any(angle not in (0, 90) for angle in half):
        raise ValueError(f"half_stack = {half!r} is not allowed. "
                         "Give the ply angles of one half as a non-empty list of 0 and 90, for example [0, 0, 90].")
    p = ply_properties(vf)
    ply = OrthotropicMaterial(p["E1"], p["E2"], p["nu12"] if nu12 is None else nu12, p["G12"], p["t_mm"])
    return LaminateProperty(half + half[::-1], ply).ABD


def evaluate(n0, n90, vf, lc1, lc2):
    """Check one design under two load cases. n0 and n90 are plies per half, loads are (Nx, Ny) in N/mm."""
    n0, n90 = _check_plies("n0", n0), _check_plies("n90", n90)
    vf = _check_vf(vf)
    loads = [_check_load_case("lc1", lc1), _check_load_case("lc2", lc2)]

    p = ply_properties(vf)
    abd = abd_matrix([0] * n0 + [90] * n90, vf)

    cases, checks = [], []
    for number, (nx, ny) in enumerate(loads, start=1):
        ex, ey = (float(e) for e in np.linalg.solve(abd, [nx, ny, 0, 0, 0, 0])[:2])
        worst = max(ex, ey, 0.0)
        util = SF * worst / p["crack_limit"]
        fibre_util = SF * worst / FIBRE_FAILURE_STRAIN
        cases.append({"ex": ex, "ey": ey, "util": util, "fibre_util": fibre_util})

        # --- explain ---
        # Resin cracks in the plies pulled across their threads: the 90-degree plies for a pull along x.
        # Fibres break in the plies pulled along their threads: the 0-degree plies for a pull along x.
        # --- end explain ---
        direction = "x" if ex >= ey else "y"
        along, across = ("0", "90") if direction == "x" else ("90", "0")
        checks.append((util, number, direction, across, "resin cracking"))
        checks.append((fibre_util, number, direction, along, "fibre breaking"))

    # On an exact tie, max keeps the first check: LC1 before LC2.
    top_util, load_case, direction, ply_group, mode = max(checks, key=lambda check: check[0])
    thickness = 2 * (n0 + n90) * p["t_mm"]
    return {
        "cases": cases,
        "governing": {"load_case": load_case, "direction": direction, "ply_group": ply_group, "mode": mode},
        "feasible": top_util <= 1,
        # mm x g/cm3 = 1000 g/m2
        "mass_g_m2": thickness * p["rho"] * 1000,
        "thickness_mm": thickness,
    }
