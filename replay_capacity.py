import csv
import math
from collections import deque
from pathlib import Path

data = Path("live-20261118-203607")
limits = {"off": 0, "strict": 2000, "permissive": 500}
scenarios = ["no_attacker", "separate_ip", "same_nat"]
service_times = [50, 200, 400]
capacity = 4  # One request in service and room for three more.


def read_surge(trial):
    times = []
    pattern = f"*-t{trial:02d}-surge-off-direct-?.csv"

    for path in sorted(data.glob(pattern)):
        with path.open(newline="") as file:
            for row in csv.DictReader(file):
                times.append(round(float(row["sent_at"]) * 1000))

    if len(times) != 20:
        raise SystemExit(f"Trial {trial}: expected 20 requests, found {len(times)}.")

    start = min(times)
    return sorted(at - start for at in times)


def simulate(surge, scenario, gap, service_ms):
    events = [(at, 0, "shared-nat") for at in surge]
    if scenario != "no_attacker":
        source = "shared-nat" if scenario == "same_nat" else "attacker-ip"
        for at in range(-1000, 14000, 250):
            events.append((at, 1, source))

    last_admitted = {}
    finishes = deque()
    limited = [0, 0]
    dropped = [0, 0]
    completed = [0, 0]
    latencies = []

    # For equal timestamps, legitimate events (0) go first.
    for at, kind, source in sorted(events):
        previous = last_admitted.get(source)
        if previous is not None and at - previous < gap:
            limited[kind] += 1
            continue
        last_admitted[source] = at

        while finishes and finishes[0] <= at:
            finishes.popleft()

        if len(finishes) == capacity:
            dropped[kind] += 1
            continue

        service_start = finishes[-1] if finishes else at
        finish = service_start + service_ms
        finishes.append(finish)
        completed[kind] += 1

        if kind == 0:
            latencies.append(finish - at)

    for kind, offered in enumerate([20, len(events) - 20]):
        if limited[kind] + dropped[kind] + completed[kind] != offered:
            raise SystemExit("An event was not accounted for.")

    latencies.sort()
    p95 = ""
    if latencies:
        p95 = latencies[math.ceil(0.95 * len(latencies)) - 1]

    return limited[0], dropped[0], completed[0], p95, limited[1], dropped[1], completed[1]


schedules = [read_surge(trial) for trial in range(1, 11)]

with open("mixed-capacity-results.csv", "x", newline="") as file:
    writer = csv.writer(file)
    writer.writerow([
        "trial", "scenario", "limiter", "assumed_service_ms",
        "legitimate_limited", "legitimate_queue_dropped",
        "legitimate_completed", "legitimate_simulated_p95_ms",
        "attacker_limited", "attacker_queue_dropped", "attacker_completed",
    ])

    for service_ms in service_times:
        for scenario in scenarios:
            for limiter, gap in limits.items():
                completions = 0
                queue_drops = 0
                for trial, surge in enumerate(schedules, start=1):
                    result = simulate(surge, scenario, gap, service_ms)
                    writer.writerow([trial, scenario, limiter, service_ms, *result])
                    queue_drops += result[1]
                    completions += result[2]

                print(f"{service_ms:3} ms | {scenario:12} | {limiter:10} | "
                      f"legitimate completed {completions}/200, "
                      f"queue drops {queue_drops}")

print("All modeled events accounted for.")
