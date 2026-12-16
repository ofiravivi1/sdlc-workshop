# Plan: Percentages and a winner

Spec: [spec.md](spec.md)

## Approach

The rules (percentages, rounding, leaders, order) live in `poll/core.py` as one new pure
function, following `CLAUDE.md`: no Streamlit, no I/O, inputs never mutated.

```python
class OptionResult(TypedDict):
    option: str
    votes: int
    percent: int
    leader: bool

def results(poll: Poll) -> list[OptionResult]: ...
```

- Percent uses integer arithmetic for round-half-up, avoiding floats and Python's banker's
  `round()`: `(votes * 200 + total) // (2 * total)`, and `0` when `total == 0`.
  Checks: 1/8 → 13, 3/8 → 38, 1/3 → 33, 1/4 → 25.
- Leader: `votes == max_votes and max_votes > 0`.
- Order: `sorted(..., key=lambda r: -r["votes"])` on the creation-order list. Python's sort
  is stable, so equal counts keep creation order.

`app.py` stays thin: it calls `results(poll)` and passes the result to one layered
`st.vega_lite_chart`: bars in results order with a tooltip (option and votes), the percentage
above each bar, and 🏆 above the percentage of every leader. There is no separate text list.
`store.py` is not touched.

Tasks 1-4 are the original plan. Tasks 5-8 were added at the user's request after seeing the
feature running; Task 6 replaced the text list from Task 4 with labels on the chart.

## Tasks

### Task 1: Percentages per option

- Acceptance criteria: spec #1, #2, #3, #8, and the 0% half of #4. `results()` returns one
  entry per option (creation order for now) with `option`, `votes` and `percent`.
- Test that proves it (`tests/test_core.py`):
  - `test_results_percent_is_share_of_total` (1 and 3 → 25, 75)
  - `test_results_percent_rounds_half_up` (1 of 8 → 13)
  - `test_results_percent_is_not_forced_to_100` (1/1/1 → 33/33/33; 3/3/2 → 38/38/25)
  - `test_results_with_zero_votes_are_all_zero_percent`
  - `test_results_leaves_the_poll_unchanged`
- Files: `poll/core.py`, `tests/test_core.py`

### Task 2: Mark the leaders

- Acceptance criteria: spec #4 (no leader at zero votes), #5, #6. Each result has `leader`.
- Test that proves it (`tests/test_core.py`):
  - `test_results_have_no_leader_with_zero_votes`
  - `test_results_mark_the_single_leader`
  - `test_results_mark_every_option_tied_for_the_lead`
- Files: `poll/core.py`, `tests/test_core.py`

### Task 3: Order by votes

- Acceptance criteria: spec #7. Highest votes first; equal counts keep creation order.
- Test that proves it (`tests/test_core.py`):
  - `test_results_are_ordered_by_votes_highest_first`
  - `test_results_with_equal_votes_keep_creation_order`
- Files: `poll/core.py`, `tests/test_core.py`

### Task 4: Show the results list in the app

- Acceptance criteria: spec #9. After votes, one line per option in results order above the
  bar chart, `🏆` on leaders; chart and `N votes so far` caption still present.
- Test that proves it (`tests/test_app.py`): extend the smoke test (wiring only) to vote,
  then assert the `st.text` lines, e.g. `"Sushi: 1 votes · 100% 🏆"` then
  `"Pizza: 0 votes · 0%"`, and that the caption is still there.
- Files: `app.py`, `tests/test_app.py`

### Task 5: Percentages on the chart, horizontal names, Hebrew-safe lines

- Acceptance criteria: spec #10, #11 (added after the first four tasks, at the user's request).
- Test that proves it (`tests/test_app.py`): the chart spec has a text layer and
  `labelAngle: 0`; a result line wraps the option name in U+2068/U+2069.
- Files: `app.py`, `tests/test_app.py`

### Task 6: Trophy on the chart, remove the text list

- Acceptance criteria: spec #9, #11 (amended at the user's request; supersedes the list from Task 4
  and the Hebrew-safe lines from Task 5).
- Test that proves it (`tests/test_app.py`): no `st.text` lines; the chart has a trophy text layer.
- Files: `app.py`, `tests/test_app.py`

### Task 7: Sort the bars by votes

- Acceptance criteria: spec #7, #10 (bars in results order, at the user's request).
- Test that proves it (`tests/test_app.py`): with Sushi leading, the chart's x sort is
  `["Sushi", "Pizza"]` (alphabetical would put Pizza first).
- Files: `app.py`, `tests/test_app.py`

### Task 8: Center the title and the question

- Acceptance criteria: spec #12.
- Test that proves it (`tests/test_app.py`): the app renders the centering style.
- Files: `app.py`, `tests/test_app.py`

## Risks

- **Banker's rounding sneaks in** (`round(12.5) == 12`). Caught by
  `test_results_percent_rounds_half_up`.
- **Float error** in `votes / total * 100` near .5. Avoided by integer arithmetic.
- **Divide by zero** on a new poll. Caught by the zero-votes tests.
- **Logic leaking into `app.py`** (sorting or leader logic in the view). Caught in
  `/sdlc:review` against `CLAUDE.md`.
- **Streamlit `AppTest` element lookup** for `st.text` may differ from expectations.
  We'd see it as a failing smoke test in Task 4, not as a silent pass.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16 after 6 questions
- [x] /sdlc:plan: 4 tasks, grown to 8 at the user's request
- [x] /sdlc:build: tasks 1-8 done
- [x] /sdlc:test: 12 criteria, 4 gaps closed, 1 regression fixed (bar tooltip)
- [x] /sdlc:review: 4 findings: 3 fixed, 1 won't fix
- [x] /sdlc:code-simplify: chart extracted into show_results_chart(), duplicate text layers merged

## Test evidence

- 2026-12-16 19:59 · task 1 RED · `uv run --no-sync python -m pytest -q` → collection error: `ImportError: cannot import name 'results' from 'poll.core'` (expected)
- 2026-12-16 20:02 · task 1 GREEN · `uv run --no-sync python -m pytest -q && uv run --no-sync python -m ruff check .` → 23 passed, All checks passed! (note: `--no-sync` because uv's managed Python 3.12 is broken on this machine; runs in the existing `.venv` on Python 3.13.9)
- 2026-12-16 20:08 · task 2 RED · `uv run python -m pytest -q` → 3 failed (`KeyError: 'leader'`, expected), 23 passed
- 2026-12-16 20:08 · task 2 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 26 passed, All checks passed!
- 2026-12-16 20:10 · task 3 RED · `uv run python -m pytest -q` → 2 failed (results in creation order, expected), 26 passed
- 2026-12-16 20:10 · task 3 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 28 passed, All checks passed!
- 2026-12-16 20:11 · task 4 RED · `uv run python -m pytest -q` → 1 failed (no `st.text` result lines rendered, expected), 27 passed
- 2026-12-16 20:11 · task 4 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 28 passed, All checks passed!
- 2026-12-16 20:12 · task 4 manual · running app at localhost:8501 with Pizza 1, Sushi 0, Salad 3 → `Salad: 3 votes · 75% 🏆`, `Pizza: 1 votes · 25%`, `Sushi: 0 votes · 0%` above the bar chart, `4 votes so far` caption present
- 2026-12-16 20:17 · task 5 RED · `uv run python -m pytest -q` → 1 failed (result lines without U+2068/U+2069, expected), 27 passed
- 2026-12-16 20:18 · task 5 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 28 passed, All checks passed!
- 2026-12-16 20:18 · task 5 manual · running app at localhost:8501, poll with Hebrew option names → percentages above each bar, horizontal names, results lines in the right order
- 2026-12-16 20:20 · task 6 RED · `uv run python -m pytest -q` → 1 failed (`st.text` result lines still rendered, expected), 27 passed
- 2026-12-16 20:20 · task 6 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 28 passed, All checks passed!
- 2026-12-16 20:21 · task 6 manual · running app at localhost:8501 → no text list; 🏆 above the leader's 43% label only; `7 votes so far` caption present
- 2026-12-16 20:21 · task 7 RED · `uv run python -m pytest -q` → 1 failed (x sort was `ascending`, expected), 27 passed
- 2026-12-16 20:21 · task 7 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 28 passed, All checks passed!
- 2026-12-16 20:22 · task 8 RED · `uv run python -m pytest -q` → 1 failed (no centering style, expected), 28 passed
- 2026-12-16 20:22 · task 8 GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 29 passed, All checks passed!
- 2026-12-16 20:22 · tasks 7-8 manual · running app at localhost:8501 → title and question centered; bars sorted 43%, 29%, 14%, 14% with 🏆 on the first
- 2026-12-16 20:26 · /sdlc:test RED · `uv run python -m pytest -q` → 1 failed (bar tooltip lost when the chart was replaced, expected), 32 passed
- 2026-12-16 20:27 · /sdlc:test GREEN · `uv run python -m pytest -q && uv run python -m ruff check .` → 33 passed, All checks passed!
- 2026-12-16 · /sdlc:review fixes · `uv run python -m pytest -q && uv run python -m ruff check .` → 37 passed, All checks passed!; checked in the browser in light and dark, with 8 long option names
- 2026-12-16 20:34 · /sdlc:code-simplify · `uv run python -m pytest -q && uv run python -m ruff check .` → 37 passed, All checks passed! (no test changed)
- 2026-12-16 20:35 · /sdlc:pr G4 · `uv run python -m pytest -q && uv run python -m ruff check .` → 37 passed, All checks passed!
