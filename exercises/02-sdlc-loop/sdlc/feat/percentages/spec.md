# Spec: Percentages and a winner

Status: Approved (2026-12-16)

## Objective

Voters and anyone watching the poll can see each option's share of the vote as a whole
percentage (like `42%`) above its bar in the chart, and which option is leading, marked
with 🏆, without working either out from the bar heights.

## Scope

In scope:
- A pure function in `poll/core.py` that returns the results: each option with its vote
  count, its percentage, and whether it is a leader, sorted for display.
- Each option's percentage above its bar in the chart, with 🏆 above the percentage of
  every leader.
- Centering the page title and the poll question.
- Tests in `tests/test_core.py` for the logic, and a smoke test in `tests/test_app.py` that
  the chart is wired to the results.

Out of scope:
- Any change to the bar chart beyond criteria 10 and 11 (e.g. no winner colour).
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
9. In the app there is no text list of results: percentages and 🏆 appear on the bar chart
   only. The `N votes so far` caption is still shown.
10. The bar chart lists the bars left to right in the order of criterion 7, shows each
    option's percentage (from criterion 1) above its bar, and the option names under the bars are horizontal.
11. 🏆 is shown above the percentage of every leader (criteria 5 and 6), and on no other bar.

12. The `🗳️ Live Poll` title and the poll question are centered on the page (added
    2026-12-16 at the user's request).

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding | Round each option on its own to a whole number | User preferred simple, honest per-option rounding over a largest-remainder fix |
| Exactly .5 | Round half up (12.5 → 13) | What people expect; Python's `round()` would give 12 (banker's rounding) |
| Shares sum to 99% or 101% | Leave it | User explicitly accepted 33/33/33 = 99% |
| Zero votes | All 0%, no 🏆 | No leader exists yet; avoid dividing by zero |
| Tie for first | 🏆 on every tied leader | Picking one arbitrarily would suggest a winner that isn't one |
| Result order | By votes, highest first | User chose leader first (leftmost bar) over fixed creation order |
| Equal counts in the order | Creation order breaks the tie | Keeps the bar order stable and predictable |
| Bar chart | Horizontal names, percentage above each bar, 🏆 above the leaders; no text list | Amended 2026-12-16: after seeing it running, user asked to remove the list and show everything on the chart |

## Open questions

- None.

## Decisions

- No ADR: no decision here has a trade-off worth recording beyond the table above.
