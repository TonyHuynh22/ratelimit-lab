# Shared-IP Rate Limiting Lab
> **Key finding:** Users who share one IP (office, school, or home NAT) lose up
> to 65% of their requests under a strict rate limit, while users with their own
> IP are never affected. The limiter can't tell an attacker from an innocent user
> sharing the same IP.
This project looks at what happens when a website limits requests from each IP
address to stop attacks. People at home, school, or a company often share one
public IP address, so if one person (or an attacker) sends too many requests,
everyone else sharing that IP can get blocked too.

(Think of a game server getting flooded on launch day — the fix for that can
accidentally lock out innocent players who share an IP with the attacker.)

## What I built

I built a lab on my PC using Docker, with NGINX in front of a web app to limit
requests by IP address. I gave some test users their own IP and had others share
one through a NAT gateway, like devices behind a home router. I used Python to
send normal requests and k6 to simulate a flood, so I could see which users
could still reach the website.

## What I found

![Success rate: own-IP vs shared-IP users](success_chart.png)

**Shared-IP users lose requests under a strict limit even with no attack:**

| Workload | Limiter | Own-IP users | Shared-IP users |
|---|---|---:|---:|
| Steady | Off | 200/200 | 200/200 |
| Steady | Strict | 200/200 | 70/200 |
| Steady | Permissive | 200/200 | 200/200 |
| Surge | Off | 200/200 | 200/200 |
| Surge | Strict | 200/200 | 50/200 |
| Surge | Permissive | 200/200 | 50/200 |

**Live flood demo — what happened to a regular user during an attack:**
- With the limiter **off**, all 10 of my regular requests timed out during the flood.
- With the **strict** limiter on, all 6 went through when the attacker had its own IP.
- Once the attacker and the regular user **shared an IP**, all 6 got a "Too Many
  Requests" (429) error.

Basically, the regular user got blocked just for sharing the same IP. Note the two
failures have different causes: with the limiter off the server was overwhelmed
(timeouts); with a shared IP the limiter itself did the blocking (429s). Same
outcome, different cause.

## What's measured vs modeled

My 10-run experiment measured real requests in my lab during normal traffic and
short surges. The flood demo was also live, but it was a quick test I ran by hand.
The offline simulation used timings from the live experiment and added simulated
attack traffic to estimate what might happen — those estimates came from the model.

## Prerequisites

You need these installed before running anything:

- **Docker** and **Docker Compose** — runs the whole lab (NGINX, the web app, the
  NAT gateway, and the clients).
- **Python 3** — runs the experiment scripts and builds the chart. Install the one
  Python dependency with `pip install -r requirements.txt` (matplotlib, used by
  `make_chart.py`).
- **k6** — only needed for the live flood demo (`run_k6_baseline.py` / `flood.js`).

I developed this on Windows, but because everything runs in Docker it should work
the same on macOS or Linux.

## How to run it

```sh
# 1. Install the Python dependency (used to build the chart)
pip install -r requirements.txt

# 2. Start the lab
docker compose -f compose.yaml -f compose.clients.yaml up -d --build

# 3. Run the live experiment (10 repetitions).
#    This creates a new results folder named live-<timestamp>/
python3 run_live_trials.py 10

# 4. Verify the run against the backend log
python3 check_live_trials.py live-<timestamp> 10

# 5. Summarize the results into live-summary.csv
#    NOTE: summarize_live.py currently points at my original run folder
#    (live-20261118-203607). Change that folder name near the top of the
#    script to your own live-<timestamp> folder before running this step.
python3 summarize_live.py > live-summary.csv

# 6. Build the success chart (success_chart.png) from live-summary.csv
python3 make_chart.py
```

To reproduce my exact numbers without re-running, the original dataset is already in
`live-20261118-203607/` and its summary is in `live-summary.csv`.

## What's in here

**The lab setup**
- `compose.yaml`, `compose.clients.yaml` — all containers and the two networks
- `Gateway.Dockerfile`, `nat-gateway.sh` — the NAT gateway (shared-IP setup)
- `web.conf` — the NGINX rate-limit config currently loaded
- `app.py` — the test web app (fixed CPU work per request)

**Traffic**
- `steady_client.py` — a legit user (sends requests, records each outcome)
- `flood.js` — the k6 attacker (flood)

**Running the experiment**
- `run_live_trials.py` — runs every condition × repetition
- `check_live_trials.py` — verifies a run against the backend log
- `summarize_live.py` — prints the summary table
- `run_k6_baseline.py` — quick k6 connectivity check

**Results**
- `live-20261118-203607/` — main 10-repetition dataset
- `live-20261118-202915/` — one-rep rehearsal
- `live-summary.csv` — summary of the main results
- `results/` — k6 flood CPU-cap calibration

**Offline simulation**
- `mixed_model.py`, `replay_mixed_window.py`, `replay_capacity.py` — the model
- `mixed-*.csv` — model outputs

**Other**
- `pilots/` — early calibration pilots (burst, spacing, warm-up)
- `docs/` — notes from the earlier proxy-based pilot
- `LAB_NOTES.md` — my day-by-day lab journal

## Limitations

I ran everything on one PC with only a few users, so the lab couldn't capture the
network delays or the number of people sharing an IP at a real school, company, or
phone carrier. My repeated runs used the same traffic patterns and gave very
consistent results. The live flood demo was small, and the rest of the flood
analysis came from a simulation. So I can show how regular users got blocked in my
setup, but I can't say how often that would happen in the real world.
