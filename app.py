"""Serve the resolution tracker web app on localhost."""

import json
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from data import GOALS
from tracker import clean_log, report


HOST = "127.0.0.1"
PORT = 8000
MAX_REQUEST_SIZE = 1_000_000
PAGE = Path(__file__).with_name("index.html")


class TrackerHandler(BaseHTTPRequestHandler):
    def send_json(self, status, value):
        body = json.dumps(value).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            body = PAGE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/config":
            self.send_json(
                200,
                {"goals": GOALS, "today": date.today().isoformat()},
            )
            return

        self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/report":
            self.send_json(404, {"error": "Not found"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(400, {"error": "Invalid Content-Length"})
            return

        if content_length < 0 or content_length > MAX_REQUEST_SIZE:
            self.send_json(413, {"error": "Request is too large"})
            return

        try:
            payload = json.loads(self.rfile.read(content_length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self.send_json(400, {"error": "Request body must be valid JSON"})
            return

        if not isinstance(payload, dict) or not isinstance(payload.get("lines"), list):
            self.send_json(400, {"error": "Request must include a lines list"})
            return

        if not all(isinstance(line, str) for line in payload["lines"]):
            self.send_json(400, {"error": "Every log entry must be text"})
            return

        today = date.today().isoformat()
        lines = payload["lines"]
        checkins, bad_lines = clean_log(lines, GOALS, today)
        self.send_json(
            200,
            {
                "today": today,
                "goals": GOALS,
                "checkins": checkins,
                "badLines": bad_lines,
                "report": report(lines, GOALS, today),
            },
        )


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), TrackerHandler)
    print(f"Resolution Tracker is running at http://{HOST}:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Resolution Tracker.")
    finally:
        server.server_close()
