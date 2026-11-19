import csv
import math
import sys
from pathlib import Path

folder = Path(sys.argv[1])


def sign_test_p(wins, losses):
    # Two-sided sign test vs a 50/50 coin. Ties are ignored.
    n = wins + losses
    if n == 0:
        return None  # no differences at all
    k = max(wins, losses)
    tail = sum(math.comb(n, i) for i in range(k, n + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def success_counts(workload, limiter, group):
    # One success count (out of 20) for each of the 10 reps
    counts = []
    for rep in range(1, 11):
        label = f"{folder.name}-t{rep:02d}-{workload}-{limiter}"
        total = 0
        for letter in "abcd":
            path = folder / f"{label}-{group}-{letter}.csv"
            with path.open(newline="") as f:
                for row in csv.DictReader(f):
                    if row["outcome"] == "success":
                        total += 1
        counts.append(total)
    return counts


for workload in ["steady", "surge"]:
    for limiter in ["off", "strict", "permissive"]:
        own = success_counts(workload, limiter, "direct")
        shared = success_counts(workload, limiter, "shared")

        own_mean = sum(own) / 10
        shared_mean = sum(shared) / 10
        own_wins = sum(1 for o, s in zip(own, shared) if o > s)
        shared_wins = sum(1 for o, s in zip(own, shared) if s > o)

        p = sign_test_p(own_wins, shared_wins)
        p_text = "no difference" if p is None else f"p={p:.4f}"

        print(f"{workload:6} {limiter:10}  own-IP {own_mean:4.1f}/20   "
              f"shared {shared_mean:4.1f}/20   own>shared {own_wins}/10   {p_text}")
