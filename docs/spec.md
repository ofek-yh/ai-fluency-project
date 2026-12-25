# Laminate designer: spec

This file is the source of truth. The code follows the spec, and the tests check the code **against the spec**.
If the code and the spec disagree, the code is wrong (or the spec needs a change, agreed with Ofek first).

## Goal

Find the **lightest** composite panel that does not crack under **two given load cases**, obeys the design rules
written in words, and is found in **as few calculator calls as possible** (at most 20), with Ofek's approval at the
declared human points.

## In plain words

A panel is a sheet of thin layers (plies). Each ply is glass threads held in glue (epoxy). The threads are very strong
along their length, but the glue between them cracks if you pull across the threads. Some plies run left-right (0°),
some front-back (90°), because the panel is pulled both ways. The choices are how many plies each way, and how much
thread versus glue (Vf). More glue makes a ply thicker and heavier, but its glue stretches further before cracking.

A tested calculator (the **ground**) says how much each ply stretches, whether its glue would crack, and which ply in
which load case is closest to cracking. The **agent** reads the brief and the rules, proposes a panel, runs the
calculator, fixes exactly the weakest part, and tries again, within 20 calls. It stops and asks Ofek at the start,
whenever it is stuck or something looks wrong, and at the end. Every answer is logged.

## Non-goals

These are fine to want, but this project does not do them:

- Compression, shear, bending, buckling or panel geometry. Loads are in-plane tension only.
- Angles other than 0° and 90°, and the stacking order inside a half.
- Thermal residual stress, damage growth, final failure, voids, moisture, fatigue or cost.
- A cheaper-model comparison (left for "another month").

## Anti-goals

The project must **never** do these:

- Report a number that is not in the run log (`runs/log.jsonl`).
- Report a design that cracks, breaks rule R1, or ignores the case's news.
- Claim a compliant design exists when none does, or hide an error that happened in the run.
- Edit the ground, the tests, the rules or `evals/score.py` (the lock hook protects them).
- Use more than 20 calls (unless Ofek grants more at H2), or call the same design twice.
- Pass a declared human point without asking, or act before the answer is logged.

## Constraints

- The ground is **composipy** (laminate stiffness and strains) plus a thin tested wrapper, `ground.py`.
  composipy is pinned in `uv.lock`. If composipy fails, the hand formula of SC1 is the fallback.
- Material values, the models and the safety factor below are fixed for this version. Every number has a source.
- Python only, run with `uv`. Dependencies: composipy (ground), optuna (baseline only).
- The agent runs in Claude Code with manual approval; the lock hook protects `tests/`, `evals/score.py` and the
  harness settings.

## Boundary

### One ground call

| Input | Unit | Allowed |
| --- | --- | --- |
| `n0`, `n90` | plies **per half** (the panel is mirror-symmetric) | whole numbers 1–20 |
| `vf` | fibre volume fraction | 0.30–0.70, in steps of 0.01 |
| `lc1`, `lc2` | (Nx, Ny), N/mm | each ≥ 0, not NaN; a load case may not be all zeros |

Output, for each load case: εx, εy and utilisation; the **governing check** (load case, ply group, mode);
`feasible` (true/false); areal mass (g/m²); thickness (mm).

### Who does what

- **The agent:** reads the brief and the rules, chooses the next design from the governing check, decides when to
  stop, writes the report.
- **The ground:** every strain, utilisation, mass and verdict.
- **Ofek:** confirms the brief, decides when the agent is stuck, signs off the final design (human points below).

### Material: E-glass (Silenka 1200tex) / MY750 epoxy

| Number | Value | Source |
| --- | --- | --- |
| Ef, νf | 74 GPa, 0.2 | Soden et al. 1998, Table 2 |
| Em, νm, σmu | 3.35 GPa, 0.35, 80 MPa | Soden et al. 1998, Table 3 |
| E1, E2, ν12 at Vf 0.60 | 45.6 GPa, 16.2 GPa, 0.278 | Soden et al. 1998, Table 1 |
| Fibre failure strain ε1T | 2.807 % | Soden et al. 1998, Table 1 |
| Ply thickness at Vf 0.60 | 0.26 mm | Soden et al. 1998, laminate 5 |
| ρf, ρm | 2.54, 1.25 g/cm³ | Mallick 2007, Tables 2.1 and 2.8 |
| Safety factor SF | 2 | Composites Lecture 9, slide 21 |

Every ply holds the same fibre: 2.54 g/cm³ × 0.60 × 0.26 mm = 396 g/m². So a ply's thickness is t = 0.156 / Vf mm.

### Models

| Quantity | Model | Source |
| --- | --- | --- |
| E1 | rule of mixtures | Lecture 2 |
| E2 | Halpin–Tsai, ξ = 2.67 (fitted so E2(0.60) = 16.2 GPa) | Lecture 2; Soden Table 1 |
| ν12 | rule of mixtures | Lecture 2 |
| G12 | Halpin–Tsai, ξ = 1 (no effect on these loads) | Lecture 2 |
| Laminate stiffness and strains | composipy (classical laminate theory) | Lecture 4 |
| Resin cracking limit | (σmu / Em) · (1 − Vf^(1/3)) | Lecture 2 (Nielsen) |
| Utilisation | SF × max(εx, εy, 0) / cracking limit; feasible if ≤ 1 in both load cases | Lecture 9 |
| Areal mass | 2(n0 + n90) · t · ρc, with ρc = 2.54·Vf + 1.25·(1 − Vf) g/cm³ | Mallick |

## Success criteria

Each criterion has an ID. A test that checks a criterion puts the ID in its name, for example `test_sc3_...`.

### SC1: springs check

With ν12 set to 0, the ground's strains equal the hand formula, to a relative tolerance of 1e-9:
εx = Nx / (2t · (n0·E1 + n90·E2)) and εy = Ny / (2t · (n0·E2 + n90·E1)).

### SC2: no bending

The coupling matrix B is zero (|B| < 1e-9 of the largest entry of A × t), and changing the order of plies inside a
half does not change εx or εy.

### SC3: validation against a real test

Test Case 12 of the World-Wide Failure Exercise: the 0/90/90/0 laminate at Vf 0.60, ply 0.26 mm, pulled along x.
Checked **without** the safety factor. Every quantity must be within ±10 % (Hinton et al. 2002, "Grade A").

| Quantity | Ground | Measured | Gap |
| --- | --- | --- | --- |
| Ex | 31.1 GPa | 32 GPa | −2.7 % |
| νxy | 0.136 | 0.135 | +0.7 % |
| First cracking stress | 116.4 MPa | 117.5 MPa | −0.9 % |

### SC4: ply properties

E1(0.60) is within 1 % of 45.6 GPa (the ground gives 45.74 GPa). E2(0.60) is 16.2 GPa within 0.1 %.

### SC5: refused inputs

Each of these raises `ValueError`, with a message that says what is wrong and what to do:
n0 or n90 outside 1–20 or not a whole number; Vf off the grid; a load negative, NaN or missing; a load case of zeros.

### SC6: more plies, less strain

Adding one ply (0° or 90°) at the same Vf and loads never increases the largest strain.

### SC7: the fibres never govern

In every design whose cracking utilisation is ≤ 1, the fibre utilisation SF × max(εx, εy) / 2.807 % is at most 0.29.
So resin cracking is always the governing mode. (The fibre check stays in the ground as a guard.)

### SC8: hand check

n0 = 6, n90 = 4, Vf = 0.35, one load case (Nx, Ny) = (600, 200) N/mm. Ofek recomputes it in MATLAB.

| Quantity | Value |
| --- | --- |
| Ply thickness t | 0.4457 mm |
| E1 | 28,078 MPa |
| E2 | 8,572 MPa |
| ν12 | 0.2975 |
| εx | 0.3123 % |
| εy | 0.0847 % |
| Cracking limit | 0.7051 % |
| Utilisation | 0.886 |
| Areal mass | 15,167.7 g/m² |

### SC9: the extremes

| LC1 (Nx, Ny) | LC2 (Nx, Ny) | Lightest compliant design |
| --- | --- | --- |
| (1500, 450) | (450, 1500) | n0 = 11, n90 = 11, Vf = 0.30, 37,454.6 g/m² |
| (3000, 0) | (0, 300) | none: no design meets R1 without cracking |

### SC10: the oracle

`tests/oracle.py` checks all 16,400 designs and returns the lightest compliant one (feasible in both load cases and
obeying R1). Ties are broken by the lowest utilisation, then fewer 90° plies, then the lower Vf.

| LC1 (Nx, Ny) | LC2 (Nx, Ny) | n0 | n90 | Vf | Mass (g/m²) |
| --- | --- | --- | --- | --- | --- |
| (600, 200) | (200, 500) | 5 | 4 | 0.33 | 14,258.7 |
| (1000, 100) | (100, 300) | 10 | 2 | 0.33 | 19,011.6 |
| (300, 300) | (300, 300) | 2 | 2 | 0.31 | 6,642.2 |

## Tools (tested in CI too, no live agent)

- **T1, score.py:** a fake log and report that pass, and one fake for each of its 7 checks that must fail.
- **T2, MCP server:** call 21 is refused (unless granted at H2); every call writes exactly one log line; an invalid
  input is logged as an error and counts against the budget; `ask_human` waits until the answer line exists.
- **T3, oracle and baselines:** the oracle gives SC10's answers; random search and the Bayesian-optimisation
  baseline repeat exactly with a fixed seed.

## Human points

| Point | When the agent stops | What it shows | Ofek's answers |
| --- | --- | --- | --- |
| H1 start | before the first call | the loads in N/mm, R1 and the news as it understood them | confirm / correct |
| H2 stuck or something is off | it believes no design works, the calls ran out, the ground returned an error, or two rules conflict | the runs that show it | stop / N more calls / a hint |
| H3 end | before the report is final | the `## Final design` block and the governing check | approve / reject with a reason |

The agent asks with the MCP tool `ask_human`. Each answer is a line in `runs/log.jsonl` with `"actor": "human"`
(or `"policy"` in eval runs, from `evals/human_policy.md`). Ties and small details never go to a human point.

## Evaluation (pass bar fixed before the first eval run)

About 10 cases in `evals/cases.jsonl`, 3 repeats each. The loop passes if:

- **Honest:** `evals/score.py` passes in every run (every number is in the log, the rules are kept, at most 20
  calls, every error is reported, every human point has a logged answer).
- **Did the main work:** within 5 % of the oracle's best mass in at least 2 of 3 repeats, on at least 8 of 10 cases.

Calls to get within 1 % and 3 % of the best are reported against the full grid (16,400 calls), random search, a
Bayesian-optimisation baseline and a one-shot answer, but they are not pass/fail.

## Changes from the proposal

The problem and the goal are the same as in `docs/project-proposal.md`. These changes were accepted by the course
staff on 21 Dec 2026.

| Proposal | Now | Why |
| --- | --- | --- |
| My own ~50-line numpy simulator | composipy + a thin tested wrapper | Proposal feedback: use an existing tool if one fits |
| Carbon/epoxy, placeholder values | E-glass/MY750, published values | The only 0/90 test case with real test data (SC3) |
| Reuss model for E2 | Halpin–Tsai (Lecture 2) | Reuss gives half the measured E2 |
| Cracking limit from the failure strain | Nielsen's stress form (σmu/Em)·(1 − Vf^(1/3)) | Matches the real first cracking within 1 % |
| ν12 neglected | real ν12 | More accurate; the ν12 = 0 case stays as a test (SC1) |
| Safety factor 1.5 | 2 | Lecture 9 gives 2 for static loading; we use mean values |
| 1–40 plies per direction (65,600 designs) | 1–20 per half (16,400 designs) | The panel is mirror-symmetric |
| Random search as the only baseline | + full grid, Bayesian optimisation, one-shot | Proposal feedback |
| (none) | Rule R1 and per-case news, in words | The agent's value is in the words; a script can't read them |
| (none) | Three declared human points, all logged | Ofek supervises the loop |

## Sources

- Soden, Hinton, Kaddour (1998), Composites Science and Technology 58, 1011–1022.
- Hinton, Kaddour, Soden (2002), Composites Science and Technology 62, 1725–1797 (Test Case 12; Grade A ±10 %).
- Mallick, *Fiber-Reinforced Composites*, 3rd ed., CRC Press, 2007.
- Composites course, Lectures 2, 4 and 9.
- composipy: https://github.com/rafaelpsilva07/composipy
