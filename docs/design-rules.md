# Design rules

These rules hold for every case. The ground does not know them: the agent must read them and obey them.
A case's brief (`question.md`) can add news for that case. News changes the case, never these rules.

## R1: plies in both directions

At least 10 % of the plies must run in each direction:

    min(n0, n90) / (n0 + n90) ≥ 0.10

Source: Composites Lecture 9, slide 15 ("5–10 % of plies in each direction"; we use the strict end).

## Units

- The ground takes loads in **N/mm** (force per mm of panel width).
- 1 kN/m = 1 N/mm (the same number).
- 1 N/m = 0.001 N/mm (divide by 1,000).
- If the brief gives loads in another unit, convert them before the first call, and show the conversion at H1.

## News a brief may give (examples)

- The supplier only has some Vf values this month (for example 0.40–0.45): use only those.
- The mould limits the panel thickness (for example at most 15 mm): the thickness is 2 · (n0 + n90) · t.
- The loads are given in another unit: convert them first (see Units).
