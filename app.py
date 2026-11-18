from hashlib import pbkdf2_hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class LabApp(BaseHTTPRequestHandler):
    def do_GET(self):
        # Do the same amount of CPU work for every request.
        pbkdf2_hmac("sha256", b"lab-request", b"lab-salt", 20_000)

        body = b"Fixed workload complete\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Lab-App", "fixed-work")
        self.end_headers()
        self.wfile.write(body)


ThreadingHTTPServer(("0.0.0.0", 8000), LabApp).serve_forever()
