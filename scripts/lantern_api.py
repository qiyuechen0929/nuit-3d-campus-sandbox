#!/usr/bin/env python3
"""
Lightweight zero-dependency Wish Lantern API for NUIT 3D Campus Sandbox.
Designed to run behind Nginx reverse proxy at /api/lanterns (127.0.0.1:8787).
"""
import json
import os
import re
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DATA_FILE = os.environ.get("LANTERN_DATA_FILE", "/var/lib/nuit-sandbox/lanterns.json")
PORT = int(os.environ.get("LANTERN_PORT", "8787"))
MAX_LANTERNS = 120
RATE_WINDOW_SEC = 15
_ip_last_post = {}


def load_lanterns():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_lanterns(items):
    os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
    tmp = DATA_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items[-MAX_LANTERNS:], f, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)


def clean_text(s, max_len):
    s = re.sub(r"[\r\n\t<>]+", " ", str(s or "")).strip()
    return s[:max_len]


class LanternHandler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] != "/api/lanterns":
            self._send_json(404, {"error": "not_found"})
            return
        self._send_json(200, load_lanterns()[-60:])

    def do_POST(self):
        if self.path.split("?")[0] != "/api/lanterns":
            self._send_json(404, {"error": "not_found"})
            return
        ip = self.headers.get("CF-Connecting-IP") or self.headers.get("X-Real-IP") or self.client_address[0]
        now = time.time()
        if now - _ip_last_post.get(ip, 0) < RATE_WINDOW_SEC:
            self._send_json(429, {"error": "too_fast"})
            return
        try:
            length = min(int(self.headers.get("Content-Length", "0")), 2048)
            body = json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "invalid_json"})
            return

        text = clean_text(body.get("text"), 36)
        if not text:
            self._send_json(400, {"error": "empty_text"})
            return
        author = clean_text(body.get("author"), 12) or "匿名东软人"
        try:
            x = max(-600.0, min(1100.0, float(body.get("x", 0))))
            y = max(6.0, min(60.0, float(body.get("y", 15))))
            z = max(-1000.0, min(600.0, float(body.get("z", 0))))
        except Exception:
            x, y, z = -58.0, 15.0, 12.0

        item = {"text": text, "author": author, "x": round(x, 1), "y": round(y, 1), "z": round(z, 1), "ts": int(now)}
        items = load_lanterns()
        items.append(item)
        save_lanterns(items)
        _ip_last_post[ip] = now
        self._send_json(201, item)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), LanternHandler)
    print(f"[NUIT Lantern API] listening on 127.0.0.1:{PORT}")
    srv.serve_forever()
