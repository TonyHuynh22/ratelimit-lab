# Lab notes

## 2026-11-18 — First Python request

- Started NGINX with Docker Compose inside the Hyper-V VM.
- Ran test_request.py against the local NGINX server.
- Got HTTP 200 and saved 200,0.005712 to results.csv.
- This was a setup check. Next I will verify separate and shared source IPs in the NGINX logs.

## 2026-11-18 — Source IP pilot

- Direct requests reached NGINX from 172.18.0.3 and 172.18.0.4.
- Requests through the proxy both reached NGINX from 172.18.0.5.
- All four requests returned HTTP 200 with rate limiting off.
- This pilot used an NGINX proxy. The final proposal describes a NAT gateway.

## 2026-11-18 — Rate-limit pilot

- Used a temporary limit of one request per minute per source IP.
- Direct clients used separate IPs and both received HTTP 200.
- Proxied clients shared one IP. Client A received 200 and client B received 429.
- This was one setup check using four requests. Final trials will use repeated, matched schedules.

## 2026-11-18 — Docker Compose pilot

- Started the web server, proxy, and both clients with Docker Compose.
- Direct requests used separate IPs and both returned HTTP 200.
- Proxied requests shared one IP. The first returned 200 and the second returned 429.

## 2026-11-18 — First labeled Python pilot

- Saved four requests to pilot-01.csv with trial ID, client, setup, status, and elapsed time.
- At one request per minute per IP, direct clients succeeded 2/2 times and proxy-shared clients succeeded 1/2 times.

## 2026-11-18 — Baseline pilot

- Ran the same four requests with rate limiting off.
- Both direct clients and both clients using the proxy returned HTTP 200.
- Saved the results in pilot-baseline-01.csv and the configuration in web-baseline.conf.

## 2026-11-18 — Timed rate limit calibration

- Sent two requests through the shared proxy with a one-second pause between client commands.
- At 30 requests per minute per IP, the responses were HTTP 200 and 429.
- At 120 requests per minute per IP, both responses were HTTP 200.
- Saved both configurations and their CSV results. The permissive setting was active at the end.

## 2026-11-18 — Strict limit with normal spacing

- Used the shared proxy with a limit of 30 requests per minute per IP.
- Paused three seconds between client commands. Both returned HTTP 200.
- Saved the two responses in pilot-strict-normal-01.csv.

## 2026-11-18 — First matched trial

- Used the strict limit of 30 requests per minute per IP.
- Used a one-second pause between client commands in both setups.
- Direct clients received HTTP 200 and 200. Shared-IP clients received HTTP 200 and 429.
- Saved all four responses in pilot-strict-matched-01.csv.
