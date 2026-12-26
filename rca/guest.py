"""Pure screenshot lane for invited agents. One independent viewport per worker."""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .data import live, put, resultfile
from .roster import HOME, PORT, TIDS, seats

GPORT = PORT + 1


class Match:
    def __init__(self, slot):
        self.slot = slot
        self.lock = threading.Lock()
        self.game = self.view = self.key = None
        self.frame = HOME / "frames" / f"{slot}.png"
        self.seat = None
        self.tag = None

    def query(self, seat, rd, batch):
        from .game import Game, Viewport

        if not (seat in seats() and seat.startswith("gpt-") and rd in [1, 2, 3]):
            raise ValueError("seat")
        if self.game and (seat, rd) != self.tag:
            return dict(status="locked", message="Slot assigned elsewhere")
        self.tag = seat, rd
        key, eff = seat.split("_")
        self.seat = seat
        if not self.view:
            self.view = Viewport()
        if self.game and batch:
            from .game import parse

            self.game.apply(parse(json.dumps(batch, ensure_ascii=False)))
        if self.game and self.game.check():
            v = self.game.verdict()
            v.update(
                seat=seat,
                rd=rd,
                engine="Codex",
                harness="Codex subagent / RCA visual controls",
                stamp=time.time(),
            )
            path = resultfile(seat, rd, v["tid"])
            if path.exists():
                raise RuntimeError("duplicate")
            put(path, v)
            self.game = None
        if not self.game:
            nextid = next((t for t in TIDS if not resultfile(seat, rd, t).exists()), None)
            if not nextid:
                self.tag = None
                live(
                    self.slot,
                    done=True,
                    stage="本轮已完成",
                    frame=None,
                    tps=None,
                    key=key,
                    effort=eff,
                    rd=rd,
                    phase="idle",
                )
                return dict(status="finished", message="Round complete. Stop now.")
            self.game = Game(self.view, nextid)
        g = self.game
        put(self.frame, g.observe())
        live("codex", retired=True, done=True)
        live(
            self.slot,
            done=False,
            phase="run",
            key=key,
            effort=eff,
            rd=rd,
            tid=g.tid,
            step=g.count + 1,
            started=g.start,
            stage=g.spec["title"] + " · 观察题面并选择动作",
            frame=time.time(),
        )
        return dict(status="running", task=g.tid, prompt=g.prompt(), frame=str(self.frame.resolve()))


matches = {k: Match(k) for k in ("g1", "g2", "g3")}


class Guest(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        if (
            self.headers.get("Origin")
            or self.headers.get("Host") != f"127.0.0.1:{GPORT}"
            or self.path != "/step"
            or self.headers.get("Content-Type") != "application/json"
        ):
            return self.send_error(403)
        try:
            n = int(self.headers["Content-Length"])
            if not 0 < n < 4000:
                raise ValueError()
            req = json.loads(self.rfile.read(n))
            m = matches[req["slot"]]
            with m.lock:
                res = m.query(req["seat"], req["round"], req["batch"])
            data = json.dumps(res, ensure_ascii=False).encode()
        except Exception:
            import traceback

            traceback.print_exc()
            return self.send_error(400)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    with ThreadingHTTPServer(("127.0.0.1", GPORT), Guest) as s:
        print("RCA guest lanes", GPORT, flush=True)
        try:
            s.serve_forever()
        finally:
            for m in matches.values():
                if m.view:
                    m.view.close()


if __name__ == "__main__":
    main()
