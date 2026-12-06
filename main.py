"""Undervisited Radar: deterministic, sustained-growth breakout ranking."""

import json
import math
import os
from pathlib import Path
import statistics
import sys


def mean(values):
    active = [value for value in values if value > 0]
    return statistics.mean(active) if active else 0.0


def projected_total(game):
    daily = game["daily_visits"]
    active = [value for value in daily if value > 0]
    if not active or daily[-1] == 0:
        return 0.0
    recent = mean(daily[-3:])
    if daily[-1] < 0.65 * recent:
        return 0.0
    # Paid/promoted bursts can last several days: inspect their onset as well
    # as the peak, and reject a burst that has already mostly faded.
    if len(active) >= 4:
        if any(right > 3.5 * left for left, right in zip(active, active[1:])):
            return 0.0
        if daily[-1] < 0.30 * max(active):
            return 0.0
    # A high maximum is legitimate during sustained exponential growth.
    # Reject it only when its neighbours fail to support the peak.
    peak = max(daily)
    if len(active) >= 4 and peak > 2.5 * statistics.median(active):
        index = daily.index(peak)
        neighbours = daily[max(0, index - 1):index] + daily[index + 1:index + 2]
        if neighbours and peak > 2.5 * max(neighbours):
            return 0.0
    baseline = mean(daily[4:7])
    if baseline:
        growth = recent / baseline
        rate = math.log(max(0.1, growth)) / 7
    else:
        # New releases have less evidence; use only their observed lifetime.
        width = min(3, max(1, len(active) // 2))
        baseline = mean(active[:width])
        separation = max(1, len(active) - width)
        rate = math.log(max(0.1, recent / baseline)) / separation
    rate = max(-0.08, min(0.20, rate))
    if len(active) < 7:
        rate = min(rate, 0.025)
    # Growth progressively fades, avoiding an unbounded exponential forecast.
    future = sum(recent * math.exp(rate * 12 * (1 - math.exp(-day / 12)))
                 for day in range(1, 31))
    favorite_rate = game["favorites"] / max(1, game["visits"])
    staying = (0.85 + min(0.18, favorite_rate * 1.8)
               + min(0.15, game["avg_session_min"] * 0.006))
    return game["visits"] + future * staying


def rank(snapshot):
    games = snapshot["games"]
    totals = [sum(game["daily_visits"][day] for game in games) for day in range(14)]
    platform_growth = sum(totals[7:]) / max(1, sum(totals[:7]))
    if platform_growth < 1.075:
        return []
    candidates = []
    for game in games:
        if isinstance(game["id"], str) and game["visits"] < 25000:
            projection = projected_total(game)
            if projection >= 55000:
                candidates.append((projection, game["id"]))
    candidates.sort(key=lambda item: (-item[0], item[1]))
    limit = 10 if platform_growth >= 1.28 else 5 if platform_growth >= 1.22 else 3
    seen = set()
    ranked = []
    for _, game_id in candidates:
        if game_id not in seen:
            ranked.append(game_id)
            seen.add(game_id)
        if len(ranked) == limit:
            break
    return ranked


def main():
    inputs = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/input")
    outputs = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/output")
    os.makedirs(outputs, exist_ok=True)
    for path in sorted(inputs.glob("*.in")):
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        result = {"ranked": rank(snapshot)}
        (outputs / f"{path.stem}.out").write_text(
            json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
