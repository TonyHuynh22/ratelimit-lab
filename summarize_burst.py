import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path

folder = Path(sys.argv[1])
backend_log = (folder / "backend.log").read_text()
backend_ids = set(re.findall(r'GET /\?id=([a-zA-Z0-9-]+) HTTP/', backend_log))

for burst in [0, 1, 3]:
    rows = []
    for path in sorted(folder.glob(f"b{burst}-*.csv")):
        with path.open(newline="") as file:
            rows.extend(csv.DictReader(file))

    if len(rows) != 20 or len({row["request_id"] for row in rows}) != 20:
        raise SystemExit(f"Burst {burst}: expected 20 unique requests.")

    outcomes = Counter(row["outcome"] for row in rows)
    reached = sum(row["request_id"] in backend_ids for row in rows)

    latencies = sorted(
        float(row["latency_ms"])
        for row in rows
        if row["outcome"] == "success"
    )

    print(f"\nBurst {burst}")
    for outcome in ["success", "rate_limited", "timeout", "http_error",
                    "connection_error", "unexpected_response"]:
        print(f"  {outcome}: {outcomes[outcome]}")
    print(f"  Matched in backend log: {reached}/{len(rows)}")

    if latencies:
        rank = math.ceil(0.95 * len(latencies))
        p95 = latencies[rank - 1]
        print(f"  Successful-request p95: {p95:.3f} ms (n={len(latencies)})")
    else:
        print("  Successful-request p95: unavailable")
