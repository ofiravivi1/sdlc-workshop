# Spec: Percentages and a winner

Status: Approved (2026-12-16)

## Objective

Voters and anyone watching the poll can see each option's share of the vote as a whole
percentage (like `42%`) and which option is leading, marked with 🏆, without working it
out from the bar chart.

## Scope

In scope:
- A pure function in `poll/core.py` that returns the results: each option with its vote
  count, its percentage, and whether it is a leader, sorted for display.
- A results list in `app.py`, above the existing bar chart, one line per option:
  `<option>: <count> votes · <pct>%`, with ` 🏆` appended for every leader.
- Tests in `tests/test_core.py` for the logic, and a smoke test in `tests/test_app.py` that
  the list is rendered.

Out of scope:
- Any change to the bar chart beyond criteria 10 and 11 (no winner colour, no reordering).
- Any change to `poll/store.py`, the saved JSON format, voting, creating or resetting a poll.
- Any change to the `N votes so far` caption.
- Making shares add up to exactly 100% (see rounding decision).
- Singular/plural wording ("1 votes" stays, matching the existing caption).

## Success criteria

1. Given a poll with votes, when results are computed, then each option's percentage is
   `count / total × 100` rounded to a whole number. Example: Pizza 1, Sushi 3 → 25% and 75%.
2. Given a share that ends in exactly .5, then it rounds up. Example: 1 vote of 8 (12.5%) → 13%.
3. Given shares whose rounded values don't sum to 100, then they are left as they are.
   Examples: 1/1/1 → 33/33/33 (99%); 3/3/2 → 38/38/25 (101%).
4. Given a poll with zero votes, then every option shows 0% and no option is a leader.
5. Given one option with the most votes, then only that option is a leader.
6. Given two or more options tied for the most votes (more than zero), then every one of
   them is a leader.
7. Results are ordered by vote count, highest first; options with equal counts keep the
   order they were created in.
8. Computing results does not change the poll passed in.
9. In the app, after votes are cast, a results list appears above the bar chart with one
   line per option in the order of criterion 7, formatted `<option>: <count> votes · <pct>%`,
   and ` 🏆` on each leader's line. The bar chart and the `N votes so far` caption are
   still shown.
10. The bar chart shows each option's percentage (from criterion 1) above its bar, and the
    option names under the bars are horizontal.
11. An option name in a right-to-left script (e.g. Hebrew) does not reorder the rest of its
    results line: the name is wrapped in Unicode isolate characters (U+2068, U+2069).

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding | Round each option on its own to a whole number | User preferred simple, honest per-option rounding over a largest-remainder fix |
| Exactly .5 | Round half up (12.5 → 13) | What people expect; Python's `round()` would give 12 (banker's rounding) |
| Shares sum to 99% or 101% | Leave it | User explicitly accepted 33/33/33 = 99% |
| Zero votes | All 0%, no 🏆 | No leader exists yet; avoid dividing by zero |
| Tie for first | 🏆 on every tied leader | Picking one arbitrarily would suggest a winner that isn't one |
| Result order | By votes, highest first | User chose leader-on-top over fixed creation order |
| Equal counts in the order | Creation order breaks the tie | Keeps the list stable and predictable |
| Bar chart | Kept, with horizontal names and a percentage above each bar; list above it | Amended 2026-12-16: user asked for both after seeing the feature running |
| Hebrew option names | Isolate the name in each results line | Found in manual testing: mixed Hebrew and English scrambled the line |

## Open questions

- None.

## Decisions

- No ADR: no decision here has a trade-off worth recording beyond the table above.
