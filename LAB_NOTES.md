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

## 2026-11-18 — Source IP pilot

- Direct requests reached NGINX from 172.18.0.3 and 172.18.0.4.
- Requests through the proxy both reached NGINX from 172.18.0.5.
- All four requests returned HTTP 200 with rate limiting off.
- This pilot used an NGINX proxy. The final proposal describes a NAT gateway.


