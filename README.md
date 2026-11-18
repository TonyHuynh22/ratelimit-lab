# Shared IP Rate Limiting Lab

This lab compares how NGINX handles two legitimate clients that
connect directly or share one source IP through a proxy.

## Files

- `compose.yaml` starts NGINX, the proxy, and the two clients.
- `web-baseline.conf`, `web-strict.conf`, and `web-permissive.conf`
  store the three limiter settings.
- `pilot_request.py` sends and measures one request.
- `run_strict_trials.py` runs the strict close-spacing batch.
- `run_remaining_trials.py` runs the other five live batches.
- The six `*-trials-01.csv` files contain the live experiment data.
- `data/pilots/` contains preliminary measurements.
- `TRIAL_PLAN.md` and `LAB_NOTES.md` document the experiment.

## Run the lab

Start the services with `docker compose up -d`. For a fresh run,
use a separate working copy and move the six existing live CSVs
out of that copy first. The runners protect existing files.

1. Copy `web-strict.conf` to `web.conf`, then run
   `docker compose restart web` and `docker compose restart gateway`.
2. Run `python3 run_strict_trials.py`.
3. Run `python3 run_remaining_trials.py`.

The one- and three-second pauses are between client commands.
The `seconds` field measures each individual HTTP request.
