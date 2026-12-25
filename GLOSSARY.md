# GLOSSARY.md · laminate designer

One word for one thing. The agent uses these words, and knows the other names.
If an _Avoid_ word is listed under two terms, ask which one is meant.

**ply**
One thin layer of glass threads held in epoxy.
_Avoid_: layer, lamina, sheet

**n0, n90**
How many plies run at 0° (along x) and at 90° (along y), counted in **one half** of the mirror-symmetric panel.
_Avoid_: number of layers

**Vf**
Fibre volume fraction: the share of a ply's volume that is glass (0.30–0.70).
_Avoid_: fibre content, fibre ratio

**load case**
One way the panel is pulled: a pair of loads (Nx, Ny) in N/mm. Every case has two, LC1 and LC2.
_Avoid_: load, loading

**utilisation**
How close the panel is to cracking, with the safety factor: 1.0 means exactly at the limit. Feasible if ≤ 1.
_Avoid_: margin, safety margin

**governing check**
The load case, ply group (0° or 90°) and mode with the highest utilisation: what to fix first.
_Avoid_: binding constraint, weakest point

**resin cracking**
The epoxy between the threads cracks when the ply is pulled across its threads. Always the governing mode here (SC7).
_Avoid_: matrix failure, transverse failure

**fibre breaking**
The glass threads themselves break. Checked as a guard; never governs here.

**safety factor (SF)**
The strains are multiplied by 2 before they are compared with the limits.

**areal mass**
Mass per square metre of panel, in g/m². The quantity to minimise.
_Avoid_: weight, mass

**feasible**
No resin cracking or fibre breaking in either load case, with the safety factor.

**compliant**
Feasible **and** obeys R1 **and** the case's news.
_Avoid_: valid, OK

**ground**
The tested calculator: composipy plus `ground.py`. It gives every number.
_Avoid_: simulator, model, calculator

**call**
One run of the ground on one design, through `evaluate_design`. The budget is 20 calls.
_Avoid_: run, query, iteration

**news**
A note in one case's brief that changes that case (supplier Vf, mould thickness, units).
_Avoid_: constraint, update

**R1**
The standing rule: at least 10 % of the plies in each direction.

**human point**
A declared moment where the agent stops and asks Ofek: H1 start, H2 stuck or something is off, H3 end.
_Avoid_: checkpoint, approval

**oracle**
The brute-force check of all 16,400 designs; it knows the true best answer.

**calls to 1 %**
How many calls a method needs before it has a compliant design within 1 % of the oracle's best mass.
