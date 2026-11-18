import subprocess
import time

compose = [
    "docker", "compose", "-p", "ratelimit-lab",
    "-f", "compose.yaml", "-f", "compose.clients.yaml",
]

# Give this run a unique label so we can find its requests in the app log.
run_id = f"k6-baseline-{time.time_ns()}"

test = """
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
    vus: 1,
    iterations: 5,
    maxRedirects: 0,
    thresholds: { checks: ['rate==1'] },
};

export default function () {
    const id = `${__ENV.RUN_ID}-${__ITER + 1}`;
    const response = http.get(`http://10.73.10.10/?id=${id}`, {
        timeout: '2s',
    });

    check(response, {
        'fixed-work app returned HTTP 200': (r) =>
            r.status === 200 && r.headers['X-Lab-App'] === 'fixed-work',
    });

    sleep(3);
}
"""

subprocess.run(compose + ["up", "-d"], check=True)

subprocess.run(
    [
        "docker", "run", "--rm", "-i",
        "--network", "ratelimit-lab_server-side",
        "-e", f"RUN_ID={run_id}",
        "grafana/k6", "run", "-",
    ],
    input=test,
    text=True,
    check=True,
)

logs = subprocess.check_output(
    compose + ["logs", "--no-color", "app"],
    text=True,
    stderr=subprocess.STDOUT,
)

matches = [line for line in logs.splitlines() if f"id={run_id}-" in line]
for line in matches:
    print(line)

if len(matches) != 5:
    raise SystemExit(f"Expected five backend log entries, found {len(matches)}.")

print("Passed: k6 sent five requests, and the backend logged all five.")
