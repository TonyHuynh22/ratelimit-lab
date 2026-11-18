import csv
from pathlib import Path

data = Path("live-20261118-203607")
limits = {"off": 0, "strict": 2000, "permissive": 500}
scenarios = ["no_attacker", "separate_ip", "same_ip"]


def read_schedule(trial):
    requests = []
    pattern = f"*-t{trial:02d}-surge-off-direct-?.csv"

    for path in sorted(data.glob(pattern)):
        with path.open(newline="") as file:
            for row in csv.DictReader(file):
                time_ms = round(float(row["sent_at"]) * 1000)
                requests.append((time_ms, row["client"]))

    if len(requests) != 20:
        raise SystemExit(f"Trial {trial}: expected 20 requests, found {len(requests)}.")

    requests.sort()
    first_time = requests[0][0]
    return [(at - first_time, client) for at, client in requests]


def replay(schedule, path, scenario, minimum_gap):
    events = []
    for at, client in schedule:
        source = "shared-nat" if path == "shared" else client
        events.append((at, 0, source))

    attacker_times = []
    if scenario != "no_attacker":
        source = "attacker-ip"
        if scenario == "same_ip":
            source = "shared-nat" if path == "shared" else "direct-a"

        # These are timestamps in a list. The script sends no requests.
        attacker_times = range(-1000, 14000, 250)
        for at in attacker_times:
            events.append((at, 1, source))

    events.sort()  # If times tie, legitimate events (0) go first.
    last_admitted = {}
    admitted = [0, 0]

    for at, kind, source in events:
        previous = last_admitted.get(source)
        if previous is None or at - previous >= minimum_gap:
            last_admitted[source] = at
            admitted[kind] += 1

    return admitted[0], admitted[1], len(attacker_times)


schedules = [read_schedule(trial) for trial in range(1, 11)]
if any(schedule[-1][0] >= 13750 for schedule in schedules):
    raise SystemExit("A legitimate schedule extends beyond the simulated window.")

with open("mixed-traffic-window.csv", "x", newline="") as file:
    writer = csv.writer(file)
    writer.writerow([
        "trial", "limiter", "path", "scenario",
        "legitimate_offered", "legitimate_admitted",
        "attacker_offered", "attacker_admitted",
    ])

    for limiter, gap in limits.items():
        for path in ["direct", "shared"]:
            for scenario in scenarios:
                legitimate_total = 0
                attacker_total = 0
                offered_total = 0

                for trial, schedule in enumerate(schedules, start=1):
                    legitimate, attacker, offered = replay(
                        schedule, path, scenario, gap
                    )
                    writer.writerow([
                        trial, limiter, path, scenario, 20,
                        legitimate, offered, attacker,
                    ])
                    legitimate_total += legitimate
                    attacker_total += attacker
                    offered_total += offered

                print(f"{limiter:10} {path:6} {scenario:12} "
                      f"legitimate {legitimate_total}/200, "
                      f"attacker {attacker_total}/{offered_total}"
                      if offered_total else
                      f"{limiter:10} {path:6} {scenario:12} "
                      f"legitimate {legitimate_total}/200, attacker n/a")
