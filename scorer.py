"""Strict output validation and the challenge's discounted score."""

import math


def score(snapshot, prediction, reference):
    picks = prediction.get("ranked")
    if not isinstance(picks, list) or len(picks) > 10:
        raise ValueError("ranked must be a list of at most ten ids")
    eligible = {g["id"] for g in snapshot["games"] if g["visits"] < 25000}
    seen = set()
    for pick in picks:
        if not isinstance(pick, str) or pick not in eligible or pick in seen:
            raise ValueError("invalid, ineligible, or repeated id")
        seen.add(pick)
    truth = set(reference["breakouts"])
    if not truth:
        return float(not picks)
    weight = lambda rank: 1 / math.log2(rank + 1)
    earned = sum(weight(i) for i, pick in enumerate(picks, 1) if pick in truth)
    length = max(len(picks), min(len(truth), 10))
    return earned / sum(weight(i) for i in range(1, length + 1))
