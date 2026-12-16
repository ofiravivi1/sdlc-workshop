"""Poll logic as plain functions over plain data.

Nothing here touches files or Streamlit. That's what makes it easy to test: every
function takes a poll and returns a value or a new poll.
"""

from __future__ import annotations

from typing import TypedDict


class Poll(TypedDict):
    question: str
    options: list[str]
    votes: dict[str, int]


def create_poll(question: str, options: list[str]) -> Poll:
    """Return a new poll with zero votes. Surrounding whitespace and blank options are dropped."""
    question = question.strip()
    cleaned = [option.strip() for option in options if option.strip()]
    if not question:
        raise ValueError("A poll needs a question.")
    if len(cleaned) < 2:
        raise ValueError("A poll needs at least two options.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Options must be unique.")
    return {"question": question, "options": cleaned, "votes": {option: 0 for option in cleaned}}


def vote(poll: Poll, option: str) -> Poll:
    """Return a copy of the poll with one more vote for `option`."""
    if option not in poll["votes"]:
        raise ValueError(f"Unknown option: {option!r}")
    votes = {**poll["votes"], option: poll["votes"][option] + 1}
    return {**poll, "votes": votes}


def tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, in the order the options were created."""
    return [(option, poll["votes"][option]) for option in poll["options"]]


def total_votes(poll: Poll) -> int:
    return sum(poll["votes"].values())


class OptionResult(TypedDict):
    option: str
    votes: int
    percent: int
    leader: bool


def results(poll: Poll) -> list[OptionResult]:
    """Each option's votes and whole-number share of the total, rounded half up.

    Each share is rounded on its own, so the shares may add up to 99 or 101.
    A poll with no votes gives every option 0% and no leader. Every option tied for the
    most votes is a leader. Highest votes first; equal counts keep creation order.
    """
    total = total_votes(poll)
    most = max(poll["votes"].values(), default=0)
    by_votes = sorted(tally(poll), key=lambda item: item[1], reverse=True)
    return [
        {
            "option": option,
            "votes": votes,
            "percent": _percent(votes, total),
            "leader": most > 0 and votes == most,
        }
        for option, votes in by_votes
    ]


def _percent(votes: int, total: int) -> int:
    """votes / total as a whole percentage, rounded half up, using integers to avoid float error."""
    if total == 0:
        return 0
    return (votes * 200 + total) // (2 * total)
