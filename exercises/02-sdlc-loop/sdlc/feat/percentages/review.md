# Review: Percentages and a winner

Reviewed 2026-12-16 by the `code-reviewer` agent in a fresh context, against
`git diff $(git merge-base HEAD main)`, the spec and the plan. Verdict: approve, no Critical
or Important findings.

| # | Severity | Location | Finding | Proposed fix | Status |
|---|---|---|---|---|---|
| 1 | Suggestion | `app.py:10` | The `h1, h3` centering rule is global, so `Create a poll` is centered too. Spec #12 asks only for the title and the poll question. | Scope the rule to the title and the question, and test it. | won't fix: user chose to keep the centering as it is |
| 2 | Suggestion | `app.py:70` | Percentage labels are `#3d9df3`: about 2.9:1 contrast on white, below WCAG AA (4.5:1), so they are hard to read in the light theme. | Drop the hardcoded color and let the Streamlit theme pick it, or use a color that works on both themes. | fixed |
| 3 | Suggestion | `app.py:59` | `labelAngle: 0` with no label width limit: many options with long names can draw over each other. Confirmed from the chart spec; not rendered. | Set a `labelLimit` or wrap labels (full name stays in the tooltip), and check with 8 long names. | fixed |
| 4 | Suggestion | `sdlc/feat/percentages/plan.md:28` | The plan's Approach still describes `st.text` lines and an untouched bar chart, and coverage says `4 tasks` while there are 8. | Update the Approach to chart-only rendering and correct the task count. | fixed |
