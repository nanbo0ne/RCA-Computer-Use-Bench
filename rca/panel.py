"""Separate loopback-only progress server. No engine credentials or raw prompts in responses."""

import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .data import snapshot
from .links import linked_template
from .roster import HOME, PORT, ROOT

cache = b"{}"
board = HOME / "panel-public" / "index.html"


def publish_completed():
    """Keep a separate read-only scorecard of fully completed seats."""
    published = 0
    while True:
        try:
            obj = json.loads(cache)
            completed = sum(e["n"] == 72 for r in obj.get("rows", []) for e in r["efforts"])
            if completed and completed != published:
                from .report import export

                data = export(board.parent, partial=True)
                published = len(data["seats"])
        except Exception as exc:
            print("Scorecard refresh:", type(exc).__name__, str(exc)[:160], flush=True)
        time.sleep(12)


def update():
    global cache
    while True:
        try:
            cache = json.dumps(snapshot(), ensure_ascii=False).encode()
        except Exception as e:
            print("panel refresh", type(e).__name__, flush=True)
        time.sleep(1.5)


class View(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, data, mime="text/html; charset=utf-8"):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'unsafe-inline' 'self'; script-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'",
        )
        self.end_headers()
        try:
            self.wfile.write(data)
        except OSError:
            pass

    def do_GET(self):
        if self.headers.get("Host", "").split(":")[0] not in {"localhost", "127.0.0.1"}:
            return self.send_error(403)
        path = urlsplit(self.path).path
        if path == "/":
            return self.send(linked_template("panel.html").encode("utf-8"))
        if path == "/status":
            return self.send(cache, "application/json; charset=utf-8")
        if re.fullmatch(r"/frame/[a-z0-9_-]{1,40}", path):
            p = HOME / "frames" / (path[7:] + ".png")
            if p.exists():
                return self.send(p.read_bytes(), "image/png")
        if path == "/report":
            if board.is_file():
                return self.send(board.read_bytes())
            return self.send(
                '<meta charset="utf-8"><p>首位选手三轮全部完成后自动生成成绩册。请稍后刷新。</p>'.encode()
            )
        if path == "/practice":
            return self.send((ROOT / "views/arena.html").read_bytes())
        if path == "/tests.json":
            return self.send((ROOT / "views/tests.json").read_bytes(), "application/json; charset=utf-8")
        if path == "/arena.js":
            return self.send((ROOT / "views/arena.js").read_bytes(), "text/javascript; charset=utf-8")
        if path == "/favicon.ico":
            return self.send(b"", "image/x-icon")
        self.send_error(404)


def main():
    threading.Thread(target=update, daemon=True).start()
    threading.Thread(target=publish_completed, daemon=True).start()
    with ThreadingHTTPServer(("127.0.0.1", PORT), View) as srv:
        print(f"RCA dashboard http://127.0.0.1:{PORT}/", flush=True)
        srv.serve_forever()


if __name__ == "__main__":
    main()
