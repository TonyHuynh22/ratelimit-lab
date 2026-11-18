import csv
import subprocess
import time
from pathlib import Path


def apply_config(config):
    # Write into the existing file that Docker mounts into NGINX.
    Path("web.conf").write_bytes(Path(config).read_bytes())
    subprocess.run(
        ["docker", "compose", "exec", "-T", "web", "nginx", "-t"],
        check=True,
    )
    subprocess.run(
        ["docker", "compose", "exec", "-T", "web", "nginx", "-s", "reload"],
        check=True,
    )


def run_request(trial, client, setup):
    service = "client-" + client.lower()

    with open("pilot_request.py") as script:
        result = subprocess.run(
            ["docker", "compose", "exec", "-T", service,
             "python", "-", trial, client, setup],
            stdin=script,
            stdout=subprocess.PIPE,
            text=True,
            check=True,
        )

    return result.stdout.strip().split(",")


batches = [
    ("off-close", "web-baseline.conf", 1),
    ("permissive-close", "web-permissive.conf", 1),
    ("off-normal", "web-baseline.conf", 3),
    ("strict-normal", "web-strict.conf", 3),
    ("permissive-normal", "web-permissive.conf", 3),
]

for name, config, pause in batches:
    filename = f"{name}-trials-01.csv"
    if Path(filename).exists():
        raise SystemExit(f"{filename} already exists. No batches were started.")

for name, config, pause in batches:
    filename = f"{name}-trials-01.csv"
    print(f"\nStarting {name}", flush=True)
    apply_config(config)

    with open(filename, "x", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["trial", "client", "setup", "status", "seconds"])

        for number in range(1, 11):
            trial = f"{name}-{number:02d}"

            if number % 2 == 1:
                setups = ["direct", "shared"]
            else:
                setups = ["shared", "direct"]

            if number % 4 in (1, 2):
                clients = ["A", "B"]
            else:
                clients = ["B", "A"]

            rows = []
            for setup in setups:
                time.sleep(3)
                rows.append(run_request(trial, clients[0], setup))
                time.sleep(pause)
                rows.append(run_request(trial, clients[1], setup))

            writer.writerows(rows)
            output.flush()
            print(f"Finished {trial}", flush=True)

print("\nSuccess counts for all six live batches")
filenames = ["strict-trials-01.csv"]
filenames += [f"{name}-trials-01.csv" for name, config, pause in batches]

for filename in filenames:
    with open(filename, newline="") as file:
        rows = list(csv.DictReader(file))

    print(filename)
    for setup in ["direct", "shared"]:
        statuses = [row["status"] for row in rows if row["setup"] == setup]
        print(f"  {setup}: {statuses.count('200')}/{len(statuses)} succeeded")
