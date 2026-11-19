# NAT Study Lab Notes

## 2026-11-18 Rebuild and main run

- Verified that the direct clients had distinct source IPs and all
  four shared clients appeared to NGINX as 10.73.10.254.
- Used live-20261118-202915 for rehearsal and live-20261118-203607
  for the main dataset. The checker verified 2,400 unique requests,
  successful-request backend matches, and the 25 ms timing check.
- During the strict shared surge, burst allowances of 0, 1, and 3
  admitted 5/20, 8/20, and 10/20 requests. Used zero burst in the main
  run to compare sustained rate settings with the same burst policy.
- Success counts were identical across repetitions within each
  condition. Successful-request latency varied across runs.
- The shared path includes a NAT gateway hop. Use each path's
  limiter-off latency as its baseline when assessing limiter effects.
- The initial `mixed_model.py` pilot uses one measured legitimate
  surge schedule and synthetic background events. It estimates admissions under a
  simplified rule. The live results cover legitimate traffic.

## 2026-11-18 k6 and offline capacity checks

- The live k6 connectivity baseline used one virtual user and five
  requests. All five returned HTTP 200 with the fixed-work marker
  and matched entries in the backend log.
- `replay_mixed_window.py` uses ten measured legitimate surge schedules
  to estimate admissions. `replay_capacity.py` uses the same ten
  schedules and adds one worker, room for four requests total,
  and hypothetical service times of 50, 200, and 400 ms.
- The checker verified 270 simulated trial-condition rows. Each
  event was counted as limited, dropped at the modeled queue,
  or completed.
- Live measurements cover legitimate traffic. Attacker admissions,
  queue drops, and overload latency are simulation results.

## 2026-11-19 CPU cap calibration (flood 500/s, limiter off, attacker own IP)
- Uncapped: 0% failed, p95 3.7ms (app absorbs flood easily -> cap needed).
- 0.5 CPU: 92.4% failed, p95 2s
- 0.25 CPU: 96.6% failed
- 0.1 CPU: 95.3% failed
- Failure saturated ~92-97% across caps; overload not sensitive to exact value.
- Locked 0.5 CPU for the experiment.
