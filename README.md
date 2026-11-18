# NAT and Per IP Rate Limiting Study

This lab tests how NGINX rate limiting affects legitimate traffic
from four clients with separate IPs or one shared NAT address.

## Experiment

Each client sent five requests, one every three seconds. The steady
workload spread the four clients evenly across each cycle. The surge
workload started them 50 ms apart. NGINX forwarded admitted requests
to a Python app that performed a fixed amount of hashing work.

The main run used ten repetitions across 12 conditions. It compared
limiting off, strict at 30 requests/minute/IP, and permissive at 120
requests/minute/IP. Both enabled limits used zero burst allowance.
The runner shuffled the order with seed 6730 and matched the client
schedule within each direct and shared pair.

## Results

| Workload | Limiter | Direct successes | Shared NAT successes |
|---|---|---:|---:|
| Steady | Off | 200/200 | 200/200 |
| Steady | Strict | 200/200 | 70/200 |
| Steady | Permissive | 200/200 | 200/200 |
| Surge | Off | 200/200 | 200/200 |
| Surge | Strict | 200/200 | 50/200 |
| Surge | Permissive | 200/200 | 50/200 |

## Files and verification

- `live-20261118-203607/` contains the main dataset and verification report.
- `live-20261118-202915/` contains the one-repetition rehearsal.
- `burst-pilot-20261118-202503/` contains the live burst calibration.
- `mixed-model-pilot.csv` contains offline admission estimates.
- `LAB_NOTES.md` records the NAT study decisions and limitations.
- `docs/PROXY_PILOT_NOTES.md` preserves the initial proxy pilot notes.

Verify the main data from the repository root:

```sh
python3 check_live_trials.py live-20261118-203607 10
```

To reproduce the live study, run the following from a machine where
these lab subnets are free:

```sh
docker compose -f compose.yaml -f compose.clients.yaml up -d --build
python3 run_live_trials.py 1
```

Use `10` for the full run. Each run creates a new results directory.

## k6 baseline and capacity simulation

- `run_k6_baseline.py` verifies five live requests against the app log.
- `replay_mixed_window.py` replays ten measured surge schedules with
  synthetic attacker events. `mixed-traffic-window.csv` contains the
  simulated admission results.
- `live-summary.csv` summarizes success, errors, and successful-request
  p95 latency for the 12 live conditions.
- `replay_capacity.py` models queueing with synthetic mixed traffic.
- `mixed-capacity-results.csv` records simulated outcomes under
  three assumed service times.
