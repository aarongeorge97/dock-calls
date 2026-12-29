"""Score a set of answers: right calls, pairs solved, and what the shift cost."""
from math import comb, sqrt

from .cases import CALLS
from .rules import ASK, GO, HOLD

ASK_COST = 15  # a few minutes of someone's time, paid on every question


def cost(call, said):
    """Invented dollars. Asking is never a disaster, only slow."""
    if said == ASK:
        return ASK_COST
    if said == call.answer:
        return 0
    if said == GO:
        return call.miss
    # Held it: wrong if it was fine to go. If a person should have been asked, it still waits.
    return call.delay


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def mcnemar(first, second):
    """Exact two-sided test for two yes/no results on the same items. Only the items where they differ count."""
    if len(first) != len(second):
        raise ValueError("the two results must cover the same items")
    only_first = sum(first[i] and not second[i] for i in range(len(first)))
    only_second = sum(second[i] and not first[i] for i in range(len(first)))
    n, k = only_first + only_second, min(only_first, only_second)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"n": len(first), "only_first": only_first, "only_second": only_second, "p": float(f"{p:.2g}")}


def score(answers, calls=CALLS):
    """answers: {call id: "go" | "hold" | "ask"}. Every call must be answered."""
    missing = [c.id for c in calls if c.id not in answers]
    bad = {k: v for k, v in answers.items() if v not in (GO, HOLD, ASK)}
    if missing or bad:
        raise ValueError(f"missing answers: {missing}; not a valid answer: {bad}")
    right = {c.id: answers[c.id] == c.answer for c in calls}
    pairs = sorted({c.pair for c in calls})
    solved = [p for p in pairs if all(right[c.id] for c in calls if c.pair == p)]
    stop = [c for c in calls if c.answer != GO]
    fine = [c for c in calls if c.answer == GO]
    k = sum(right.values())
    return {
        "right": k, "calls": len(calls), "ci95": [round(x, 3) for x in wilson(k, len(calls))],
        "pairs_solved": len(solved), "pairs": len(pairs),
        "public_pairs": sum(c.pair in solved and c.basis == "public" for c in calls) // 2,
        "house_pairs": sum(c.pair in solved and c.basis == "house" for c in calls) // 2,
        "waved_through": sum(answers[c.id] == GO for c in stop), "should_stop": len(stop),
        "stopped_needlessly": sum(answers[c.id] != GO for c in fine), "fine": len(fine),
        "questions": sum(answers[c.id] == ASK for c in calls),
        "cost": sum(cost(c, answers[c.id]) for c in calls),
    }


def baseline(always):
    return score({c.id: always for c in CALLS})
