"""Local HTTP portfolio demo with a stable legacy response and opt-in pagination."""
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

SLOTS = [
    {"id": f"slot-{i:02}", "starts_at": f"2030-01-15T{8 + i:02}:00:00Z"}
    for i in range(1, 8)
]
MAX_LIMIT = 50
DEFAULT_LIMIT = 3


def read_parameter(params, name, default, minimum, maximum):
    values = params.get(name)
    if values is None:
        return default
    if len(values) != 1:
        raise ValueError(f"{name} must appear once")
    raw = values[0]
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 9:
        raise ValueError(f"{name} must be an integer")
    value = int(raw)
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        target = urlsplit(self.path)
        demo_files = {
            "/demo": ("index.html", "text/html; charset=utf-8"),
            "/demo/": ("index.html", "text/html; charset=utf-8"),
            "/demo.js": ("demo.js", "text/javascript; charset=utf-8"),
            "/demo/demo.js": ("demo.js", "text/javascript; charset=utf-8"),
        }
        if target.path in demo_files:
            filename, content_type = demo_files[target.path]
            data = (Path(__file__).resolve().parent / "docs" / filename).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if target.path == "/slots":
            # Never apply defaults from the new route to the legacy contract.
            return self.send_json(200, SLOTS)
        if target.path != "/v2/slots":
            return self.send_json(404, {"error": "route not found"})
        try:
            params = parse_qs(target.query, keep_blank_values=True, max_num_fields=10)
            if set(params) - {"offset", "limit"}:
                raise ValueError("only offset and limit are supported")
            offset = read_parameter(params, "offset", 0, 0, len(SLOTS))
            limit = read_parameter(params, "limit", DEFAULT_LIMIT, 1, MAX_LIMIT)
        except ValueError as error:
            return self.send_json(400, {"error": str(error)})
        end = min(offset + limit, len(SLOTS))
        return self.send_json(
            200,
            {"items": SLOTS[offset:end], "next_offset": end if end < len(SLOTS) else None},
        )


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("Listening at http://127.0.0.1:8000", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
