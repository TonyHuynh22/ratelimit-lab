import csv
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

client = sys.argv[1]
group_start = float(sys.argv[2])
offset = float(sys.argv[3])
run_id = sys.argv[4]

writer = csv.writer(sys.stdout)
writer.writerow([
    "request_id", "client", "scheduled_at", "sent_at",
    "delay_ms", "latency_ms", "status", "outcome",
])

for number in range(1, 6):
    scheduled_at = group_start + offset + (number - 1) * 3
    time.sleep(max(0, scheduled_at - time.time()))

    request_id = f"{run_id}-{client}-{number}"
    url = f"http://10.73.10.10/?id={request_id}"
    sent_at = time.time()
    started = time.monotonic()
    status = ""

    try:
        with urlopen(url, timeout=2) as response:
            status = response.status
            response.read()
            if status == 200 and response.headers.get("X-Lab-App") == "fixed-work":
                outcome = "success"
            else:
                outcome = "unexpected_response"
    except HTTPError as error:
        status = error.code
        outcome = "rate_limited" if status == 429 else "http_error"
        error.close()
    except TimeoutError:
        outcome = "timeout"
    except URLError as error:
        outcome = "timeout" if isinstance(error.reason, TimeoutError) else "connection_error"
    except OSError:
        outcome = "connection_error"

    delay_ms = (sent_at - scheduled_at) * 1000
    latency_ms = (time.monotonic() - started) * 1000

    writer.writerow([
        request_id, client, f"{scheduled_at:.6f}", f"{sent_at:.6f}",
        f"{delay_ms:.3f}", f"{latency_ms:.3f}", status, outcome,
    ])
