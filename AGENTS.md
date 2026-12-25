# ai-fluency-project: laminate designer

An agent designs the lightest glass/epoxy panel that does not crack under two load cases.
`docs/spec.md` is the source of truth. `docs/design-rules.md` holds the rules in words.

## Commands

- Set up: `uv sync`
- All tests: `uv run pytest`

## Rules

- Work only inside this project. If a permission or the sandbox blocks something, stop and tell me.
- Read `docs/spec.md` before you change code. If the code and the spec disagree, stop and tell me. Do not decide
  which one is right.
- Never edit, delete or skip anything in `tests/`, `evals/score.py`, `docs/design-rules.md` or `.claude/settings.json`
  and `.claude/hooks/`. If a test fails, fix the code, not the test.
- Never change the material values, the models or the safety factor unless the spec changed.
- Run everything with `uv run`. Never use pip. Do not add a dependency without asking me.
- Every number you report comes from the ground or a command you ran: say which. Never compute a number in your head.
- Explanations in code go between `# --- explain ---` and `# --- end explain ---`, so I can delete them easily.
- Use the words in `GLOSSARY.md`.
- Do not push. Do not change `.github/`.

## When you design a panel

- Call the ground only through the MCP tool `evaluate_design`. Budget: 20 calls. Every call counts, including
  refused ones. Never call the same design twice.
- Before the first call, convert the loads to N/mm and stop at **H1** (`ask_human`): show the loads, R1 and the news.
- If no design seems to work, the calls run out, the ground returns an error, or two rules conflict: stop at **H2**.
- Before the report is final: stop at **H3** with the `## Final design` block.
- After each `ask_human`, wait for the answer, then follow it.
- Finish with the `## Final design` block (n0, n90, Vf, mass, governing check, run number), then your reasoning,
  then every error or problem in the run.
