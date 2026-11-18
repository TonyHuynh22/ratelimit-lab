import csv
import random
import subprocess
import sys
import time
from pathlib import Path

COMPOSE = ["docker", "compose", "-f", "compose.yaml",
           "-f", "compose.clients.yaml"]

RATES = {"off": 0, "strict": 30, "permissive": 120}
OFFSETS = {
    "steady": [0, 0.75, 1.50, 2.25],
    "surge": [0, 0.05, 0.10, 0.15],
}


def load_config(config):
    Path("web.conf").write_text(config)
    subprocess.run(COMPOSE + ["exec", "-T", "web", "nginx", "-t"], check=True)
    subprocess.run(COMPOSE + ["exec", "-T", "web", "nginx", "-s", "reload"],
                   check=True)


def limiter_config(setting):
    zone = ""
    rule = ""
    if setting != "off":
        zone = (
            f"limit_req_zone $binary_remote_addr zone={setting}:1m "
            f"rate={RATES[setting]}r/m;\n"
        )
        rule = f"        limit_req zone={setting};\n        limit_req_status 429;\n"

    return zone + """server {
    listen 80;
    location / {
""" + rule + """        proxy_pass http://app:8000;
    }
}
"""


def run_group(folder, label, workload, group, letters):
    start = time.time() + 5
    workers = []

    for letter, offset in zip(letters, OFFSETS[workload]):
        client = f"{group}-{letter}"
        path = folder / f"{label}-{client}.csv"
        command = COMPOSE + [
            "exec", "-T", client, "python", "-",
            client, str(start), str(offset), label,
        ]
        with open("steady_client.py") as script, path.open("x") as output:
            process = subprocess.Popen(command, stdin=script, stdout=output)
        workers.append((process, path))

    exit_codes = [process.wait() for process, path in workers]
    if any(exit_codes):
        raise SystemExit(f"A client failed. Partial results are in {folder}.")

    for process, path in workers:
        with path.open(newline="") as file:
            if len(list(csv.DictReader(file))) != 5:
                raise SystemExit(f"Expected five request records in {path}.")


def main():
    repetitions = int(sys.argv[1])
    if repetitions not in (1, 10):
        raise SystemExit("Use 1 for a rehearsal or 10 for the main run.")

    folder = Path("live-" + time.strftime("%Y%m%d-%H%M%S"))
    folder.mkdir()
    original_config = Path("web.conf").read_text()
    (folder / "web-before.conf").write_text(original_config)
    rng = random.Random(6730)

    try:
        with (folder / "execution-order.csv").open("x", newline="") as file:
            order = csv.writer(file)
            order.writerow(["trial", "workload", "setting", "group", "clients"])

            for trial in range(1, repetitions + 1):
                conditions = [(workload, setting)
                              for workload in OFFSETS for setting in RATES]
                rng.shuffle(conditions)

                for workload, setting in conditions:
                    load_config(limiter_config(setting))
                    groups = ["direct", "shared"]
                    letters = list("abcd")
                    rng.shuffle(groups)
                    rng.shuffle(letters)

                    label = f"{folder.name}-t{trial:02d}-{workload}-{setting}"
                    for group in groups:
                        order.writerow([trial, workload, setting, group,
                                        "".join(letters)])
                        file.flush()
                        print(trial, workload, setting, group, flush=True)
                        run_group(folder, label, workload, group, letters)
    finally:
        try:
            with (folder / "backend.log").open("x") as log:
                subprocess.run(
                    COMPOSE + ["logs", "--no-color", "--no-log-prefix", "app"],
                    stdout=log, check=True,
                )
        finally:
            load_config(original_config)

    print(f"Finished. Results saved in {folder}")


if __name__ == "__main__":
    main()
