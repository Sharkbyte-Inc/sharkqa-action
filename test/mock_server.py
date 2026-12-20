"""A stand-in for SharkQA's suite webhook, for testing the action in CI.

POST /api/webhooks/suites/<token>               starts run "run-1"
GET  /api/webhooks/suites/<token>/runs/run-1    "running" twice, then the final result

The token picks the outcome: "pass" passes, anything else fails. Requests
without "Authorization: Bearer secret" get a 401, as the real API does.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

polls = {}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authorized(self):
        if self.headers.get("Authorization") != "Bearer secret":
            self._send(401, {"error": "Invalid or missing bearer token."})
            return False
        return True

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        if not self._authorized():
            return
        with open("requests.log", "ab") as log:
            log.write(self.path.encode() + b" " + body + b"\n")
        self._send(200, {"suite_run_id": "run-1"})

    def do_GET(self):
        if not self._authorized():
            return
        parts = self.path.strip("/").split("/")
        token = parts[3] if len(parts) > 3 else ""
        polls[token] = polls.get(token, 0) + 1
        passed = token == "pass"
        tests = [
            {"name": "Sign in", "status": "passed"},
            {"name": "Checkout", "status": "passed" if passed else "failed"},
        ]
        if polls[token] < 3:
            self._send(200, {"status": "running", "terminal": False, "passed": False,
                             "tests": tests[:1]})
            return
        self._send(200, {
            "status": "passed" if passed else "failed",
            "terminal": True,
            "passed": passed,
            "summary": {"total": 2, "passed": 2 if passed else 1,
                        "failed": 0 if passed else 1, "skipped": 0},
            "tests": tests,
            "suite_name": "Smoke",
            "suite_url": "https://app.sharkqa.com/test-suites/abc/edit",
            "suite_run_url": "https://app.sharkqa.com/projects/xyz/test-runs",
        })

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
