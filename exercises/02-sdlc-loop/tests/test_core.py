import pytest

from poll.core import create_poll, results, tally, total_votes, vote


def make_poll():
    return create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])


def test_create_poll_starts_with_zero_votes():
    poll = make_poll()

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi", "Salad"]
    assert poll["votes"] == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_create_poll_trims_whitespace_and_drops_blank_options():
    poll = create_poll("  Lunch?  ", [" Pizza ", "", "   ", "Sushi"])

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi"]


def test_create_poll_needs_a_question():
    with pytest.raises(ValueError, match="question"):
        create_poll("   ", ["Pizza", "Sushi"])


def test_create_poll_needs_two_options():
    with pytest.raises(ValueError, match="two options"):
        create_poll("Lunch?", ["Pizza", ""])


def test_create_poll_rejects_duplicate_options():
    with pytest.raises(ValueError, match="unique"):
        create_poll("Lunch?", ["Pizza", "Pizza"])


def test_vote_adds_one_vote_to_the_option():
    poll = vote(make_poll(), "Sushi")

    assert poll["votes"]["Sushi"] == 1
    assert poll["votes"]["Pizza"] == 0


def test_vote_leaves_the_original_poll_unchanged():
    original = make_poll()

    vote(original, "Pizza")

    assert original["votes"]["Pizza"] == 0


def test_vote_for_an_unknown_option_raises():
    with pytest.raises(ValueError, match="Unknown option"):
        vote(make_poll(), "Burgers")


def test_tally_keeps_the_order_options_were_created_in():
    poll = vote(vote(make_poll(), "Salad"), "Salad")

    assert tally(poll) == [("Pizza", 0), ("Sushi", 0), ("Salad", 2)]


def test_total_votes_counts_every_vote():
    poll = vote(vote(vote(make_poll(), "Pizza"), "Sushi"), "Pizza")

    assert total_votes(poll) == 3


def test_total_votes_is_zero_for_a_new_poll():
    assert total_votes(make_poll()) == 0


def poll_with_votes(counts):
    """A poll whose options are A, B, C... with the given vote counts."""
    options = [chr(ord("A") + i) for i in range(len(counts))]
    poll = create_poll("Which?", options)
    for option, count in zip(options, counts, strict=True):
        for _ in range(count):
            poll = vote(poll, option)
    return poll


def percents(poll):
    return {result["option"]: result["percent"] for result in results(poll)}


def test_results_percent_is_share_of_total():
    assert percents(poll_with_votes([1, 3])) == {"A": 25, "B": 75}


def test_results_percent_rounds_half_up():
    assert percents(poll_with_votes([1, 7]))["A"] == 13


def test_results_percent_is_not_forced_to_100():
    assert percents(poll_with_votes([1, 1, 1])) == {"A": 33, "B": 33, "C": 33}
    assert percents(poll_with_votes([3, 3, 2])) == {"A": 38, "B": 38, "C": 25}


def test_results_with_zero_votes_are_all_zero_percent():
    assert percents(make_poll()) == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_results_include_each_options_vote_count():
    counts = {result["option"]: result["votes"] for result in results(poll_with_votes([2, 1]))}

    assert counts == {"A": 2, "B": 1}


def test_results_leaves_the_poll_unchanged():
    poll = poll_with_votes([2, 1])
    before = {**poll, "votes": dict(poll["votes"]), "options": list(poll["options"])}

    results(poll)

    assert poll == before


def leaders(poll):
    return {result["option"] for result in results(poll) if result["leader"]}


def test_results_have_no_leader_with_zero_votes():
    assert leaders(make_poll()) == set()


def test_results_mark_the_single_leader():
    assert leaders(poll_with_votes([1, 3, 2])) == {"B"}


def test_results_mark_every_option_tied_for_the_lead():
    assert leaders(poll_with_votes([2, 1, 2])) == {"A", "C"}


def order(poll):
    return [result["option"] for result in results(poll)]


def test_results_are_ordered_by_votes_highest_first():
    assert order(poll_with_votes([1, 3, 2])) == ["B", "C", "A"]


def test_results_with_equal_votes_keep_creation_order():
    assert order(poll_with_votes([1, 2, 1, 2])) == ["B", "D", "A", "C"]
