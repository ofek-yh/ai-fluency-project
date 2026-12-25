---
name: laminate-sizing
description: How to size the panel with few calls - read the governing check and make the cheapest fix. Use whenever you design a panel with evaluate_design.
---

# Laminate sizing: read the governing check, fix the cheapest thing

1. **Units first.** Convert both load cases to N/mm (`docs/design-rules.md`). Note any news in the brief.
2. **Start.** Choose n0 and n90 in proportion to the loads along x and y, obeying R1, at Vf 0.40
   (or inside the supplier's range, if the news gives one).
3. **Read the governing check** after every call:
   - εx governs (pulled along x) → add 0° plies.
   - εy governs (pulled along y) → add 90° plies.
   - Estimate the new count as the old count × the utilisation in that direction, rounded up. Keep R1.
4. **When the design is feasible, try to make it lighter:** one ply fewer in the direction with the lower
   utilisation, if the utilisations say it could still pass.
5. **Vf next.** Lower Vf adds glue: the ply is thicker and heavier, but cracks later. Try Vf 0.30, 0.40 and 0.50
   first, then move 0.01 at a time around the best one. Size the plies again at each Vf.
6. **Check the news before every call:** supplier Vf range, mould thickness 2 · (n0 + n90) · t.
7. **Stop** when you have a compliant design and the log shows its lighter neighbours fail: go to H3.
   Stuck, out of calls, an error, or two rules in conflict: go to H2. Never call the same design twice.
