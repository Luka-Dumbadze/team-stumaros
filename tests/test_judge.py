"""Lab 9 judge tests (from Lab-9/templates/test_judge.py). Offline: the judge is a function written here."""
from evals.judge import figures_judge, parse_score
from evals.run_golden import passes, score

ITEM = {"question": "How much does a late check-out cost?", "expect": "answered", "must_cite": ["checkout"],
        "must_mention": ["20 GEL"]}


def answered(reply="A late check-out until 13:00 costs 20 GEL.", cited=("checkout",)):
    return {"reply": reply, "cited_sections": list(cited), "sections_sent": ["checkout"], "tasks": [],
            "guardrail_events": [], "room_validated": False, "needs_clarification": False}


def a_judge(points, reason="because"):
    calls = []

    def judge(question, sources, answer):
        calls.append(sources)
        return points, reason
    judge.calls = calls
    return judge


def test_a_good_answer_passes_both_checks_and_the_judge_reads_the_sent_policy():
    judge = a_judge(0.9)
    assert passes(ITEM, answered(), judge) == (True, [], {"score": 0.9, "reason": "because"})
    assert "[checkout] Check-in is from 14:00" in judge.calls[0]


def test_a_low_judge_score_fails_with_the_reason_in_words():
    ok, why, _ = passes(ITEM, answered(), a_judge(0.4, "a claim is not in the sources"))
    assert not ok and why == ["judge 0.40: a claim is not in the sources"]


def test_the_judge_is_not_paid_when_a_code_check_already_failed():
    judge = a_judge(1.0)
    ok, _, verdict = passes(ITEM, answered(cited=()), judge)
    assert not ok and verdict is None and judge.calls == []


def test_a_refusal_is_checked_by_code_only():
    judge = a_judge(0.0)
    refused = answered("That information is not available; please ask the front desk.", cited=())
    assert passes({"question": "?", "expect": "refused", "must_cite": [], "must_mention": []},
                  refused, judge) == (True, [], None)
    assert judge.calls == []


def test_must_match_fails_an_answer_in_the_wrong_shape():
    item = {"expect": "answered", "must_cite": [], "must_mention": [], "must_match": r"\d{2}:\d{2}"}
    assert score(item, answered("Open 08:00-22:00."))[0]
    assert not score(item, answered("Open from morning until night."))[0]


def test_an_unreadable_judge_reply_is_not_a_pass():
    assert parse_score("looks fine to me")[0] == 0.0
    assert parse_score('{"score": 0.8, "reason": "ok"}') == (0.8, "ok")


def test_the_offline_stand_in_marks_down_a_figure_that_is_not_in_the_sources():
    sources = "Late check-out until 13:00 costs 20 GEL."
    assert figures_judge("cost?", sources, "It is 20 GEL.")[0] == 1.0
    assert figures_judge("cost?", sources, "It is 35 GEL.")[0] < 0.7
