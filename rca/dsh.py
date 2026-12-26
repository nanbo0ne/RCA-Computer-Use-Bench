"""DeepSeek Harness headless integration. DSH invokes one bounded native tool.
The relay sends the contestant only the current test prompt, action history and image.
No real system input, web or code tools are exposed to a contestant.
"""

import json
import os
import secrets
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psutil

from .roster import DSH, HOME


def stop_tree(p):
    if p is None or p.poll() is not None:
        return
    try:
        main = psutil.Process(p.pid)
        tree = main.children(recursive=True)
        for x in tree[::-1] + [main]:
            try:
                x.terminate()
            except psutil.NoSuchProcess:
                pass
        for x in psutil.wait_procs(tree + [main], timeout=4)[1]:
            try:
                x.kill()
            except psutil.NoSuchProcess:
                pass
    except psutil.NoSuchProcess:
        pass


def settings(url):
    return [
        dict(
            id="llm-pi-ai",
            config={
                "providers": {
                    "rca": {
                        "apiKeyEnv": "RCA_SESSION",
                        "api": "openai-completions",
                        "baseURL": url + "/v1",
                        "models": [
                            {
                                "id": "rca-vision",
                                "input": ["text", "image"],
                                "contextWindow": 32768,
                                "maxTokens": 2048,
                            }
                        ],
                    }
                }
            },
        ),
        dict(id="agent-default-model", config={"provider": "rca", "model": "rca-vision"}),
        dict(insert=[dict(id="rca-vision", name=Path(__file__).with_name("vision.mjs").as_uri())]),
        *[
            dict(id=name, disabled=True)
            for name in "session-title-llm tool-bash tool-pwsh tool-fs tool-fs-search agent-instructions tool-jobs tool-agent-team tool-subagent-control tool-subagent tool-subagent-fork tool-todo tool-web tool-skill tool-goal tool-workflow".split()
        ],
    ]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def post(self):
        srv = self.server
        if self.headers.get("Authorization") != "Bearer " + srv.secret:
            return self.send_error(403)
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 5_000_000:
            return self.send_error(400)
        req = json.loads(self.rfile.read(n))
        if self.path == "/step":
            t = req.get("turn")
            if t != srv.turn or not srv.pending:
                return self.send_error(409)
            srv.pending = False
            srv.job.execute()
            body = b"Viewport refreshed."
            mime = "text/plain"
        elif self.path == "/v1/chat/completions":
            if "rca_screen" not in [t["function"]["name"] for t in req.get("tools", [])]:
                raise RuntimeError("DSH did not register the visual tool")
            if srv.pending:
                raise RuntimeError("DSH did not dispatch rca_screen")
            if srv.job.complete():
                terminal = True
            else:
                srv.job.policy()
                terminal = srv.job.complete()
            srv.turn += 1
            srv.pending = not terminal
            delta = {"role": "assistant"}
            if terminal:
                delta["content"] = "END"
            else:
                delta["tool_calls"] = [
                    dict(
                        index=0,
                        id=f"call_{srv.turn}",
                        type="function",
                        function=dict(name="rca_screen", arguments=json.dumps({"turn": srv.turn})),
                    )
                ]

            def chunk(d, stop=None):
                o = {
                    "id": "rca" + str(srv.turn),
                    "model": "rca-vision",
                    "created": int(time.time()),
                    "object": "chat.completion.chunk",
                    "choices": [{"index": 0, "delta": d, "finish_reason": stop}],
                }
                return "data: " + json.dumps(o) + "\n\n"

            body = (
                chunk(delta) + chunk({}, "stop" if terminal else "tool_calls") + "data: [DONE]\n\n"
            ).encode()
            mime = "text/event-stream"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            self.post()
        except (ConnectionError, BrokenPipeError) as e:
            self.server.error = e
        except Exception as e:
            self.server.error = e
            try:
                self.send_error(500)
            except Exception:
                pass


class DSHRunner:
    def __init__(self, worker):
        if not DSH.is_file():
            raise FileNotFoundError(DSH.name)
        self.root = HOME / "harness" / worker
        self.root.mkdir(exist_ok=True, parents=True)
        self.server = s = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        url = "http://127.0.0.1:" + str(s.server_port)
        self.patch = self.root / "vision.yml"
        self.patch.write_text(json.dumps(settings(url)), encoding="utf-8")
        self.env = {
            k: v
            for k, v in os.environ.items()
            if not any(
                x in k.upper()
                for x in ("DEEPSEEK", "_KEY", "TOKEN", "PASSWORD", "_SECRET", "AZURE_", "API_KEY")
            )
        }
        self.env.update(
            DSH_HOME=str(self.root / "dsh"),
            RCA_ENDPOINT=url,
            NO_PROXY="127.0.0.1,localhost",
            DSH_DISABLE_TELEMETRY="1",
            DO_NOT_TRACK="1",
        )
        threading.Thread(target=s.serve_forever, daemon=True).start()

    def run(self, job, timeout):
        s = self.server
        s.turn = 0
        s.pending = False
        s.secret = secrets.token_urlsafe(24)
        s.job = job
        s.error = None
        log = self.root / "last.log"
        with log.open("wb") as out:
            p = subprocess.Popen(
                [
                    str(DSH),
                    "--profile",
                    "headless",
                    "--patch",
                    str(self.patch),
                    "--json",
                    "--approval-policy",
                    "never",
                    "RCA",
                ],
                cwd=self.root,
                env={**self.env, "RCA_SESSION": s.secret},
                stdin=subprocess.DEVNULL,
                stdout=out,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            start = time.monotonic()
            try:
                while p.poll() is None:
                    if s.error is not None:
                        raise s.error
                    if time.monotonic() - start > timeout:
                        raise TimeoutError("DSH runner")
                    time.sleep(0.055)
                if s.error:
                    raise s.error
                if p.returncode or not s.turn or s.pending or not job.complete():
                    raise RuntimeError(
                        f"DSH stopped ({p.returncode}, turns={s.turn}). Check private last.log"
                    )
            finally:
                stop_tree(p)
                s.secret = None
        return s.turn

    def close(self):
        self.server.shutdown()
        self.server.server_close()


if __name__ == "__main__":

    class Probe:
        count = 0

        def complete(self):
            return self.count >= 2

        def policy(self):
            print("proposal", self.count + 1)

        def execute(self):
            self.count += 1
            print("dispatch", self.count)

    r = DSHRunner("integration")
    try:
        print("DSH native tool check:", r.run(Probe(), 50))
    finally:
        r.close()
