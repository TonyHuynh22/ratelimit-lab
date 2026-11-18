import subprocess
import time


def run_request(trial, client, setup):
    service = "client-" + client.lower()

    with open("pilot_request.py") as script:
        result = subprocess.run(
            ["docker", "compose", "exec", "-T", service,
             "python", "-", trial, client, setup],
            stdin=script,
            capture_output=True,
            text=True,
        )

    if result.returncode != 0:
        raise SystemExit(result.stderr.strip() or "The client command failed.")

    return result.stdout


with open("strict-trials-01.csv", "x") as output:
    output.write("trial,client,setup,status,seconds\n")

    for number in range(1, 11):
        trial = f"strict-{number:02d}"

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
            time.sleep(1)
            rows.append(run_request(trial, clients[1], setup))

        output.writelines(rows)
        output.flush()
        print("Finished", trial, flush=True)
