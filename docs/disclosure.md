# AI-usage disclosure

This file is the running record of how you used AI tools in this project: what you
delegated to them, and where your own judgement stepped in. Add **one line at the end
of every exercise session**, commit it, and keep the file to the end of the course.

Each line says three things:

1. the week;
2. what you used an AI tool for (which tool and model, and what it did);
3. how you checked the result, and what you kept, changed or rejected.

If you used no AI tool in a session, say so in the line.

The format, with an example (copy the shape, not the words):

```text
- WNN · <tool and model> · Used for: <what it did> · Checked by: <how you checked it; what you changed or rejected>
- W02 · none · Used for: nothing; I made the changes myself · Checked by: reading the files on GitHub after the merge
```

## My log
- W01 · Claude (Opus) · Used for: shaping my topic and drafting project-proposal.md from my composites course material · Checked by: reading every sentence against my formula sheet and lab report; I cut the scope to tension only
- W02 · Claude (Opus) · Used for: finding what was missing in my M1 submission and the steps to fix it · Checked by: checking both repos on GitHub myself and reading git status before every commit
- W03 · GitHub Copilot CLI (Copilot Fusion) · Used for: explaining cooling.py, checking the team files with the team-check skill, and writing a commit message · Checked by: reading every command before approving it and checking the commit with git show before pushing it myself
- W04 · none in this project · Used for: nothing in this repo; that week's AI work was in Tutorial_4 · Checked by: —
- W05 · none in this project · Used for: nothing in this repo; that week's AI work was in Tutorial_5 · Checked by: —
- W06 · Claude (claude.ai) · Used for: choosing the ground library (composipy) and the material data (WWFE papers) · Checked by: vetting the repo myself (licence, tests, activity) and reading every number in the papers' tables
- W07 · Claude (claude.ai) · Used for: freezing the design, a simulation to check the 20-call budget, and drafting the staff email · Checked by: the staff answered 7 of 8 questions yes; my own MATLAB and Excel calculators give the same numbers as composipy
- W08 · Claude (claude.ai) + Claude Code (Opus 5.6) · Used for: spec, rules, glossary and skill drafts; ground tests; Claude Code wrote ground.py · Checked by: I edited the drafts; ran uv run pytest myself (43 passed) and git status (only ground.py new, tests/ unchanged); approved every edit; reviewed its four extra choices
