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
- The offline mixed-traffic model uses one measured schedule and
  synthetic background events. It estimates admissions under a
  simplified rule. The live results cover legitimate traffic.
