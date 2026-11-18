import csv
import math
import sys
from collections import Counter
from pathlib import Path

folder = Path("live-20261118-203607")
writer = csv.writer(sys.stdout)
writer.writerow([
    "workload", "limiter", "path", "requests", "successes",
    "success_pct", "http_429", "timeouts", "other_errors",
    "p95_success_ms",
])

for workload in ["steady", "surge"]:
    for limiter in ["off", "strict", "permissive"]:
        for path in ["direct", "shared"]:
            rows = []
            pattern = f"*-t??-{workload}-{limiter}-{path}-?.csv"

            for filename in sorted(folder.glob(pattern)):
                with filename.open(newline="") as file:
                    rows.extend(csv.DictReader(file))

            if len(rows) != 200:
                raise SystemExit(
                    f"{workload}/{limiter}/{path}: expected 200 rows, found {len(rows)}."
                )

            counts = Counter(row["outcome"] for row in rows)
            successes = counts["success"]
            rejected = counts["rate_limited"]
            timeouts = counts["timeout"]
            other_errors = len(rows) - successes - rejected - timeouts

            latencies = sorted(
                float(row["latency_ms"])
                for row in rows
                if row["outcome"] == "success"
            )
            p95 = ""
            if latencies:
                p95 = f"{latencies[math.ceil(0.95 * len(latencies)) - 1]:.3f}"

            writer.writerow([
                workload, limiter, path, len(rows), successes,
                f"{100 * successes / len(rows):.1f}",
                rejected, timeouts, other_errors, p95,
            ])
