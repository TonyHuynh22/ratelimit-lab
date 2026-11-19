import csv
from pathlib import Path

pilot = Path("pilots/spacing-pilot-20261118-202148")
legitimate = []

# Use one measured schedule for both modeled IP arrangements.
for path in sorted(pilot.glob("surge-direct-*.csv")):
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            legitimate.append((float(row["sent_at"]), row["client"]))

if len(legitimate) != 20:
    raise SystemExit(f"Expected 20 surge records, found {len(legitimate)}.")

legitimate.sort()
start = legitimate[0][0]
events = [(sent - start, "legitimate", client)
          for sent, client in legitimate]

# These timestamps represent fictional background requests.
for number in range(60):
    events.append((number / 5, "background", "background-ip"))

events.sort()
settings = [("off", 0), ("strict", 30), ("permissive", 120)]

with open("mixed-model-pilot.csv", "x", newline="") as output:
    writer = csv.writer(output)
    writer.writerow(
        ["setting", "group", "time_s", "kind", "source_ip", "admitted"]
    )

    for setting, rate in settings:
        for group in ["direct", "shared"]:
            last_admitted = {}
            admitted_counts = {"legitimate": 0, "background": 0}

            for at, kind, client in events:
                source = client
                if kind == "legitimate" and group == "shared":
                    source = "shared-ip"

                previous = last_admitted.get(source)
                admitted = (
                    rate == 0 or previous is None or at - previous >= 60 / rate
                )

                if admitted:
                    last_admitted[source] = at
                    admitted_counts[kind] += 1

                writer.writerow([setting, group, f"{at:.6f}",
                                 kind, source, int(admitted)])

            print(setting, group, admitted_counts)

first_wave = legitimate[3][0] - start
print(f"Measured span of first direct surge wave: {first_wave:.3f} s")
