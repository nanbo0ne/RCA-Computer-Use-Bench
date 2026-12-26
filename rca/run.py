"""A strict screenshot-only benchmark using DeepSeek Harness for tool dispatch."""

import argparse
import base64
import json
import os
import time

import psutil
import requests

from .data import live, load, put, resultfile, speed
from .dsh import DSHRunner
from .game import BUILD, RULES, Game, Viewport, parse
from .gpu import Device, Meter
from .roster import HOME, LLM_PORT, MODELS, TIDS, files, seats

MAX_NEW = 1536


def setup(key, effort, prompt, frame, alias):
    uri = "data:image/png;base64," + base64.b64encode(frame).decode("ascii")
    msgs = [
        dict(role="system", content=RULES),
        dict(
            role="user",
            content=[dict(type="image_url", image_url=dict(url=uri)), dict(type="text", text=prompt)],
        ),
    ]
    d = dict(
        model=alias,
        messages=msgs,
        max_tokens=MAX_NEW,
        stream=True,
        stream_options={"include_usage": True},
    )
    if key == "flash":
        d["thinking"] = {"type": "disabled" if effort == "off" else "enabled"}
        if effort != "off":
            d["reasoning_effort"] = effort
    else:
        d["temperature"] = 0
        if MODELS[key]["engine"] == "Strata":
            d["reasoning_effort"] = effort
        elif key == "q9":
            d["chat_template_kwargs"] = {"enable_thinking": effort == "on"}
        elif key in ("muse", "museu"):
            d["chat_template_kwargs"] = {"reasoning_effort": effort}
        else:
            d["chat_template_kwargs"] = (
                dict(enable_thinking=False)
                if effort == "off"
                else dict(enable_thinking=True, reasoning_effort=effort)
            )
    return d


class BackendError(RuntimeError):
    pass


class Backend:
    def __init__(self, key, alias, secret=None, engine=None):
        self.key = key
        self.alias = alias
        self.url = (
            "https://api.deepseek.com" if key == "flash" else f"http://127.0.0.1:{LLM_PORT}/v1"
        ) + "/chat/completions"
        self.http = requests.Session()
        self.http.trust_env = key == "flash"
        self.engine = engine or MODELS[key]["engine"]
        if secret:
            self.http.headers.update(Authorization="Bearer " + secret)

    def infer(self, d, progress, deadline):
        start = time.monotonic()
        first = None
        last = None
        usage = {}
        tim = {}
        reason = ""
        chunks = 0
        content = []
        report = start
        with self.http.post(
            self.url, json=d, stream=True, timeout=(20, 160), allow_redirects=False
        ) as r:
            if r.status_code != 200:
                if self.key != "flash":
                    print("Local provider error", r.status_code, r.text[:240], flush=True)
                raise BackendError(f"Provider HTTP {r.status_code}")
            for line in r.iter_lines(chunk_size=1):
                if time.time() >= deadline:
                    raise TimeoutError("trial")
                if not line.startswith(b"data:"):
                    continue
                data = line[5:].strip()
                if data == b"[DONE]":
                    break
                packet = json.loads(data)
                if packet.get("error"):
                    raise BackendError("SSE provider error")
                if packet.get("timings"):
                    tim.update(packet["timings"])
                if packet.get("usage"):
                    usage.update(packet["usage"])
                for row in packet.get("choices", []):
                    delta = row.get("delta") or {}
                    text = delta.get("content") or ""
                    if text or delta.get("reasoning_content") or delta.get("reasoning"):
                        now = time.monotonic()
                        if first is None:
                            first = now
                        last = now
                        chunks += 1
                        if now - report > 1:
                            progress((chunks - 1) / max(0.02, now - first))
                            report = now
                        if text:
                            content.append(text)
                    if row.get("finish_reason"):
                        reason = row["finish_reason"]
        if not reason and not usage and not tim:
            raise BackendError("incomplete response")
        count = usage.get("completion_tokens") or tim.get("predicted_n") or tim.get("generated") or 0
        sec = (tim.get("predicted_ms") or tim.get("decode_ms") or tim.get("generation_ms") or 0) / 1000
        rate = tim.get("predicted_per_second") or tim.get("decode_tok_s")
        n = max(0, int(count) - 1)
        timing = "engine"
        if rate and rate > 0 and n:
            sec = n / rate
        if not sec and first and last:
            sec = last - first
            timing = "stream"
        if sec <= 0 or not n:
            n = 0
            sec = 0
        metrics = dict(
            decoded=n,
            decode_s=round(sec, 6),
            tokens=count,
            timing=timing,
            finish=reason,
            wall=round(time.monotonic() - start, 3),
            input_tokens=usage.get("prompt_tokens"),
            ttft=round(first - start, 4) if first else None,
        )
        return "".join(content), metrics


class Episode:
    def __init__(self, view, tid, backend, effort, rd, worker, meter):
        self.key = backend.key
        self.effort = effort
        self.backend = backend
        self.rd = rd
        self.worker = worker
        self.meter = meter
        self.seat = self.key + "_" + effort
        self.metrics = []
        self.game = Game(view, tid)
        if meter:
            meter.reset()
        self.update("启动独立会话", frame=True)

    def update(self, what, tps=None, frame=False):
        g = self.game
        if frame:
            put(HOME / "frames" / f"{self.worker}.png", g.observe())
        live(
            self.worker,
            phase="run",
            key=self.key,
            rd=self.rd,
            engine=self.backend.engine,
            tid=g.tid,
            effort=self.effort,
            step=g.count + 1,
            started=g.start,
            stage=g.spec["title"] + " · " + what,
            tps=tps,
            done=False,
            retired=False,
            gpu=self.meter.board if self.meter else None,
            **({"frame": time.time()} if frame else {}),
        )

    def complete(self):
        return self.game.check()

    def policy(self):
        g = self.game
        d = setup(self.key, self.effort, g.prompt(), g.observe(), self.backend.alias)
        self.update("读取截图", speed(self.metrics[-1:]))
        try:
            raw, metrics = self.backend.infer(
                d, lambda x: self.update("生成动作 · 流式估速", round(x, 1)), g.start + g.timeout
            )
        except TimeoutError:
            g.exit = "timeout"
            return
        self.batch = parse(raw)
        self.metrics.append(metrics)
        self.update("执行 " + str(len(self.batch)) + " 个动作", speed([metrics]))

    def execute(self):
        g = self.game
        g.apply(self.batch)
        self.update(
            "已执行 · " + g.exit if g.exit else "观察新画面", speed(self.metrics[-1:]), frame=True
        )

    def save(self, wall):
        g = self.game
        r = g.verdict()
        if self.meter:
            r.update(self.meter.values())
        r.update(
            seat=self.seat,
            rd=self.rd,
            engine=self.backend.engine,
            stamp=time.time(),
            harness="DSH headless + RCA visual controls",
            turns=self.metrics,
            elapsed=round(wall, 3),
            actions_s=r["elapsed"],
            decoded=sum(x["decoded"] for x in self.metrics),
            decode_s=sum(x["decode_s"] for x in self.metrics),
            tps=speed(self.metrics),
        )
        f = resultfile(self.seat, self.rd, g.tid)
        if f.exists():
            raise FileExistsError(f)
        put(f, r)
        print(self.seat, self.rd, g.tid, g.exit, g.count, r["score"], r["elapsed"], r["tps"], flush=True)


def run_seats(key, backend, meter, which=None, rounds=None, tasks=None, worker=None):
    worker = worker or ("flash" if key == "flash" else "local")
    view = Viewport()
    dsh = DSHRunner(worker)
    try:
        for effort in which or MODELS[key]["efforts"]:
            seat = key + "_" + effort
            assert seat in seats()
            for rd in rounds or range(1, 4):
                for tid in tasks or TIDS:
                    path = resultfile(seat, rd, tid)
                    if path.exists():
                        if load(path)["build"] != BUILD:
                            raise RuntimeError("suite checksum changed")
                        continue
                    if (HOME / "control" / ("pause-" + worker)).exists():
                        return False
                    for attempt in range(3):
                        t = time.time()
                        try:
                            job = Episode(view, tid, backend, effort, rd, worker, meter)
                            dsh.run(job, job.game.timeout + 75)
                            job.save(time.time() - t)
                            break
                        except Exception as e:
                            msg = str(type(e).__name__) + (
                                " " + str(e) if isinstance(e, BackendError) else ""
                            )
                            print("infrastructure", seat, rd, tid, attempt, msg, flush=True)
                            put(
                                HOME / "incidents" / f"{seat}-{rd}-{tid}-{time.time_ns()}.json",
                                dict(seat=seat, rd=rd, tid=tid, message=msg, time=time.time()),
                            )
                            live(worker, phase="error", stage="链路异常 · " + msg, tps=None)
                            if attempt == 2 or "401" in msg or "402" in msg:
                                raise
                            time.sleep(3 * (attempt + 1))
        live(worker, done=True, stage="当前队列已完成", phase="idle", tps=None, frame=None)
        return True
    finally:
        dsh.close()
        view.close()


def attach(key, pid, base=None):
    model = MODELS[key]
    proc = psutil.Process(pid)
    if model["engine"] == "llama.cpp":
        if proc.name().lower() not in ("llama-server.exe", "llama-server"):
            raise ValueError("invalid process")
        props = requests.get(f"http://127.0.0.1:{LLM_PORT}/props", timeout=10).json()
        if (
            props["model_alias"] != key
            or not props["modalities"]["vision"]
            or not files(key)[0].samefile(props["model_path"])
        ):
            raise ValueError("model mismatch")
        backend = Backend(key, key, engine="llama.cpp " + props["build_info"])
    else:
        raise ValueError("use launcher for Strata")
    dev = Device()
    base = base if base is not None else dev.used() - dev.processes().get(pid, 0)
    dev.close()
    meter = Meter(pid, base)
    return backend, meter


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("model", choices=MODELS)
    cli.add_argument("--pid", type=int)
    cli.add_argument("--efforts", nargs="+")
    cli.add_argument("--rounds", nargs="+", type=int)
    cli.add_argument("--tasks", nargs="+", choices=TIDS)
    cli.add_argument("--worker")
    args = cli.parse_args()
    if args.model == "flash":
        b, m = (
            Backend(
                "flash",
                "deepseek-flash",
                os.environ["DEEPSEEK_API_KEY"],
                "DeepSeek API / deepseek-flash",
            ),
            None,
        )
    else:
        if not args.pid:
            cli.error("PID required for local attach")
        b, m = attach(args.model, args.pid)
    try:
        run_seats(args.model, b, m, args.efforts, args.rounds, args.tasks, args.worker)
    finally:
        if m:
            m.close()


if __name__ == "__main__":
    main()
