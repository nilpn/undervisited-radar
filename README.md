# Undervisited Radar

A small, deterministic Python 3.13 entry using only the standard library.

Run `python3 main.py` to read every `/input/<id>.in` and write
`/output/<id>.out`. The output directory is created automatically. The entry
never reads stdin or prints, and returns at most ten distinct, eligible string
ids (`visits < 25000`). For local use, directory arguments are supported:

```sh
python3 main.py ./input ./output
```

The ranker compares platform totals across the two weeks to abstain on weak
weeks and set a list-length cap. Each eligible game's recent active-day mean
is compared with days 8–10 ago. A decaying growth forecast estimates the next
30 days; favorites per visit and session length provide small adjustments.
Abrupt bursts, faded peaks, and last-day collapses are rejected. New releases
use observed nonzero days and conservative growth. Scores are sorted descending
with id as the deterministic tie-breaker. No reference outcomes, names, dates,
or practice ids are used by the entry.

## Practice validation

```sh
python3 runner.py /path/to/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-kit
```

The runner copies p01–p12 into a temporary input directory inside this repo,
executes the entry, checks that it is silent, validates every pick, and uses
`scorer.py` to apply the exact discounted-score formula. It ignores ex1.
The scorer uses `breakouts` as truth, never the reference's ordering or
ineligible outcomes. Invalid output raises an error. Empty truth earns 1
only for empty predictions.

After two heuristic passes:

| Snapshot | Score | Picks |
| --- | ---: | ---: |
| p01 | 0.469279 | 3 |
| p02 | 0.469279 | 3 |
| p03 | 0.765361 | 3 |
| p04 | 0.508740 | 3 |
| p05 | 0.553146 | 5 |
| p06 | 0.173428 | 3 |
| p07 | 0.631144 | 9 |
| p08 | 0.793584 | 10 |
| p09 | 0.611756 | 10 |
| p10 | 1.000000 | 0 |
| p11 | 1.000000 | 0 |
| p12 | 1.000000 | 0 |

Pass counts: **11/12 at 0.2**, **11/12 at 0.4**, **7/12 at 0.6**.
These are practice results, not a guarantee about hidden snapshots. p06 is
the remaining weak case. Local execution used Python 3.14; Python 3.13 was
not installed, and the source uses Python 3.13-compatible standard APIs.

Licensed under MIT; see LICENSE.
