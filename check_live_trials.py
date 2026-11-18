import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

folder = Path(sys.argv[1])
repetitions = int(sys.argv[2])

with (folder / "execution-order.csv").open(newline="") as file:
    order = list(csv.DictReader(file))

expected = {
    (trial, workload, setting, group)
    for trial in range(1, repetitions + 1)
    for workload in ["steady", "surge"]
    for setting in ["off", "strict", "permissive"]
    for group in ["direct", "shared"]
}
actual = {
    (int(row["trial"]), row["workload"], row["setting"], row["group"])
    for row in order
}
if actual != expected or len(order) != len(expected):
    raise SystemExit("The execution-order CSV has missing or duplicate groups.")

backend_log = (folder / "backend.log").read_text()
backend_ids = set(re.findall(r"GET /\?id=([a-zA-Z0-9-]+) HTTP/", backend_log))
seen_ids = set()
rates = defaultdict(list)
problems = []

for item in order:
    trial = int(item["trial"])
    workload = item["workload"]
    setting = item["setting"]
    group = item["group"]
    label = f"{folder.name}-t{trial:02d}-{workload}-{setting}"
    rows = []

    for letter in "abcd":
        path = folder / f"{label}-{group}-{letter}.csv"
        with path.open(newline="") as file:
            client_rows = list(csv.DictReader(file))
        if len(client_rows) != 5:
            raise SystemExit(f"Expected five requests in {path.name}.")
        rows.extend(client_rows)

    for row in rows:
        request_id = row["request_id"]
        if request_id in seen_ids:
            raise SystemExit(f"Duplicate request ID: {request_id}")
        seen_ids.add(request_id)

        reached = request_id in backend_ids
        if row["outcome"] == "success" and not reached:
            problems.append(f"Successful request missing from backend log: {request_id}")
        if row["outcome"] == "rate_limited" and reached:
            problems.append(f"Rate-limited request found in backend log: {request_id}")

    counts = Counter(row["outcome"] for row in rows)
    if setting == "off" and counts["success"] != 20:
        problems.append(f"Limiter-off group had a failed request: {label}-{group}")

    delay = max(float(row["delay_ms"]) for row in rows)
    if delay > 25:
        problems.append(f"Send delay over 25 ms: {label}-{group} ({delay:.3f} ms)")

    latencies = sorted(float(row["latency_ms"]) for row in rows
                       if row["outcome"] == "success")
    p95 = f"{latencies[math.ceil(0.95 * len(latencies)) - 1]:.3f}" if latencies else "n/a"
    rates[workload, setting, group].append(counts["success"])
    print(f"{trial:02d} {workload:6} {setting:10} {group:6} "
          f"p95={p95} ms, max send delay={delay:.3f} ms, outcomes={dict(counts)}")

print(f"\nVerified {len(seen_ids)} unique request records.")
for condition, counts in sorted(rates.items()):
    print(*condition, f"successes per trial: {min(counts)}–{max(counts)} of 20")

if problems:
    print("\nReview before proceeding:")
    for problem in problems:
        print("-", problem)
    raise SystemExit(1)

print("\nChecks passed.")
