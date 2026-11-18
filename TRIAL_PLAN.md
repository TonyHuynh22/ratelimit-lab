# Rate limit calibration plan

- Use the same two clients for direct and proxy-shared requests.
- Test three settings: off, strict (30 requests per minute per IP),
  and permissive (120 requests per minute per IP).
- Use no burst allowance when the limiter is on.
- For the normal check, send client B's request 3 seconds after client A's.
- For the close-together check, send client B's request 1 second after client A's.
- Wait at least 3 seconds after the last request before starting the next check.
- Save the trial ID, limiter setting, request spacing, IP setup, client,
  HTTP status, and elapsed time.
- Verify the expected outcomes in a pilot before choosing the final settings.
