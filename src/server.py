import os
import json
import signal
import sys
import time

from http.server import BaseHTTPRequestHandler, HTTPServer
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Histogram,
    generate_latest
)

GREETING = os.environ.get(
    "GREETING", "Expense Tracker API is running"
)
API_KEY = os.environ.get("API_KEY", "")

EXPENSES = [
    {"id": 1, "title": "Coffee", "amount": 4.50, "category": "Food"},
    {"id": 2, "title": "Subway ticket", "amount": 2.00, "category": "Transport"},
    {"id": 3, "title": "Books", "amount": 25.00, "category": "Education"}
]

REQUESTS = Counter(
    "http_requests_total",
    "Requests served by method, route and status code",
    ["method", "route", "code"]
)

DURATION = Histogram(
    "http_request_duration_seconds",
    "Time to answer a request in seconds",
    ["method", "route"]
)

ROUTES = {"/", "/healthz", "/expenses", "/metrics"}


class ExpenseTrackerHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        start = time.perf_counter()

        if self.path == "/healthz":
            code = 200
            body = b"ok"
            ctype = "text/plain"

        elif self.path == "/":
            code = 200
            body = json.dumps({"message": GREETING}).encode()
            ctype = "application/json"

        elif self.path == "/expenses":
            code = 200
            body = json.dumps(EXPENSES).encode()
            ctype = "application/json"

        elif self.path == "/metrics":
            code = 200
            body = generate_latest()
            ctype = CONTENT_TYPE_LATEST

        else:
            code = 404
            body = b"not found"
            ctype = "text/plain"

        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

        seconds = time.perf_counter() - start

        route = self.path if self.path in ROUTES else "unmatched"

        REQUESTS.labels("GET", route, str(code)).inc()

        DURATION.labels("GET", route).observe(seconds)

        print(json.dumps({
            "level": "info",
            "msg": "request",
            "method": "GET",
            "route": route,
            "status": code,
            "duration_s": round(seconds, 4)
        }), flush=True)

    def log_message(self, *args):
        pass


def make_server(port):
    return HTTPServer(("0.0.0.0", port), ExpenseTrackerHandler)


if __name__ == "__main__":
    signal.signal(
        signal.SIGTERM,
        lambda signum, frame: sys.exit(0)
    )

    port = int(os.environ.get("PORT", "8080"))
    server = make_server(port)

    print(json.dumps({
        "level": "info",
        "msg": f"Expense Tracker API listening on port {port}"
    }), flush=True)

    server.serve_forever()
