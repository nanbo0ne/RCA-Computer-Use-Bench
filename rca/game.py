"""Isolated offline browser appliance. The policy receives observe() bytes only."""

import hashlib
import json
import math
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor

from playwright.sync_api import sync_playwright

from .data import load
from .roster import ROOT, TIDS

W, H = 1280, 832
Q = load(ROOT / "views/tests.json")
BUCKET = {"E": (15, 300, 0.25), "M": (35, 600, 0.35), "R": (60, 1200, 0.4)}
RULES = """你是电脑操作员。只依据题目、当前截图及自己的操作记录完成任务。每次只输出 JSON 二维数组，包含 1 至 4 个连续动作。坐标使用整张截图归一化 0–1000，左上角 [0,0]，右下角 [1000,1000]。优先点击控件中心，页面变化后先看新图。
动作格式 ["click",x,y] 左击，["drag",x1,y1,x2,y2] 拖拽，["scroll",x,y,dy] 在指定位置滚动（dy 为像素，正数向下），["type","文本"] 向当前焦点输入，["key","Control+a"] 快捷键，可用 Tab、Enter、Backspace、Escape、Home、End、ArrowLeft、ArrowRight 等，["wait"] 等待动态内容，["done"] 结束。示例 [["click",500,300],["type","abc"]]。不用代码、解释或 Markdown。成功会自动结束。"""


def spec_hash():
    h = hashlib.sha256()
    for fn in ["arena.html", "arena.js", "tests.json"]:
        h.update((ROOT / "views" / fn).read_text("utf-8-sig").encode())
    h.update(RULES.encode())
    return h.hexdigest()


BUILD = spec_hash()


def parse(text):
    if not isinstance(text, str):
        return [["invalid"]]
    txt = text.strip().split("</think>")[-1].strip()
    try:
        start = txt.index("[")
        a, end = json.JSONDecoder().raw_decode(txt[start:])
        if a and isinstance(a[0], str):
            a = [a]
        if not a or len(a) > 4:
            raise ValueError()
        return [x if isinstance(x, list) and x and isinstance(x[0], str) else ["invalid"] for x in a]
    except (ValueError, TypeError, IndexError, KeyError):
        return [["invalid"]]


def score(tid, v, steps, bad=0):
    """One identical rubric per run. No reward for inaction or unsafe shortcuts."""
    ok = v["win"] and not v["severe"]
    errors = v["errors"] + bad
    pct = 0 if v["severe"] else round(20 * v["progress"], 3)
    points = dict(
        goal=60 if ok else 0,
        progress=pct,
        accuracy=max(0, 10 - 2 * errors) if ok else 0,
        efficiency=round(10 * min(1, Q[tid]["ref"] / max(1, steps)), 3) if ok else 0,
    )
    return dict(
        score=round(sum(points.values()), 3),
        points=points,
        ok=ok,
        ads=v["ads"],
        severe=v["severe"],
        errors=errors,
    )


class Viewport:
    """Only the referee touches the state, completely separate from the model input."""

    def __init__(self):
        self.pool = ThreadPoolExecutor(1, thread_name_prefix="rca-view")
        self.call(self._start)

    def call(self, fn, *args):
        return self.pool.submit(fn, *args).result(timeout=75)

    def _start(self):
        self.p = sync_playwright().start()
        args = [
            "--disable-gpu",
            "--disable-background-networking",
            "--disable-sync",
            "--no-first-run",
            "--disable-extensions",
            "--disable-features=Translate",
        ]
        self.browser = self.p.chromium.launch(
            channel=os.getenv("RCA_BROWSER", "msedge") or None, headless=True, args=args
        )
        self.page = None
        self.version = self.browser.version
        self.html = (
            (ROOT / "views/arena.html")
            .read_text("utf-8-sig")
            .replace(
                '<script src="arena.js"></script>',
                "<script>window.RCA_AUTOMATED=true;\n"
                + (ROOT / "views/arena.js").read_text("utf-8-sig")
                + "</script>",
            )
        )

    def _reset(self, tid):
        if self.page:
            self.page.context.close()
        ctx = self.browser.new_context(
            viewport={"width": W, "height": H},
            device_scale_factor=1,
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
            service_workers="block",
            accept_downloads=False,
            offline=True,
            reduced_motion="reduce",
        )
        ctx.route("**/*", lambda route: route.abort())
        pg = self.page = ctx.new_page()
        pg.set_default_timeout(4000)
        pg.set_content(self.html, wait_until="load")
        pg.evaluate("(id)=>{window.RCA.reset(id)}", tid)
        pg.evaluate("document.fonts.ready")
        return pg.screenshot()

    def reset(self, tid):
        return self.call(self._reset, tid)

    def _act(self, batch):
        p = self.page
        result = []

        def xy(x, y):
            if not all(type(n) in (int, float) and 0 <= n <= 1000 for n in (x, y)):
                raise ValueError()
            return round(x * (W - 1) / 1000), round(y * (H - 1) / 1000)

        for a in batch:
            invalid = False
            try:
                op, *args = a
                if op == "click":
                    p.mouse.click(*xy(*args))
                elif op == "drag" and len(args) == 4:
                    start = xy(*args[:2])
                    end = xy(*args[2:])
                    p.mouse.move(*start)
                    p.mouse.down()
                    p.mouse.move(*end, steps=12)
                    p.mouse.up()
                elif (
                    op == "scroll"
                    and len(args) == 3
                    and type(args[2]) in (int, float)
                    and math.isfinite(args[2])
                ):
                    p.mouse.move(*xy(*args[:2]))
                    p.mouse.wheel(0, max(-1200, min(1200, int(args[2]))))
                    p.wait_for_timeout(80)
                elif (
                    op == "type" and len(args) == 1 and isinstance(args[0], str) and len(args[0]) <= 150
                ):
                    p.keyboard.insert_text(args[0])
                elif op == "key" and len(args) == 1 and isinstance(args[0], str):
                    k = {
                        "Ctrl+a": "Control+a",
                        "ctrl+a": "Control+a",
                        "Control+A": "Control+a",
                        "Return": "Enter",
                        "Space": "Space",
                    }.get(args[0], args[0])
                    if not re.fullmatch(
                        r"Control\+a|Shift\+Tab|Tab|Enter|Space|Home|End|Escape|PageDown|PageUp|Backspace|Delete|Arrow(Right|Left|Up|Down)|[0-9a-zA-Z]",
                        k,
                    ):
                        raise ValueError()
                    p.keyboard.press(k)
                elif op not in ("wait", "done") or args:
                    raise ValueError()
            except (TypeError, ValueError, OverflowError):
                invalid = True
            v = p.evaluate("window.RCA.advance()")
            result.append((a if not invalid else ["invalid"], v, invalid))
            if v["win"] or v["severe"] or a[0] == "done":
                break
        return result, p.screenshot()

    def act(self, batch):
        return self.call(self._act, batch)

    def close(self):
        def stop():
            self.browser.close()
            self.p.stop()

        try:
            self.call(stop)
        finally:
            self.pool.shutdown(wait=False)


class Game:
    def __init__(self, viewport, tid):
        assert tid in TIDS
        self.view = viewport
        self.tid = tid
        self.spec = Q[tid]
        self.limit, self.timeout, _ = BUCKET[tid[0]]
        self.frame = viewport.reset(tid)
        self.start = time.time()
        self.log = []
        self.invalid = 0
        self.exit = None
        self.state = dict(win=False, progress=0.0, severe=False, ads=0, errors=0)
        self.unchanged = 0
        self.count = 0
        self.first = hashlib.sha256(self.frame).hexdigest()

    def observe(self):
        return self.frame

    def prompt(self):
        prev = json.dumps(self.log[-12:], ensure_ascii=False, separators=(",", ":"))
        return (
            self.spec["text"]
            + "\n最近的已执行动作 "
            + prev
            + f"\n剩余动作 {self.limit - self.count}。只输出下一批动作。"
        )

    def check(self):
        if not self.exit and time.time() - self.start >= self.timeout:
            self.exit = "timeout"
        return bool(self.exit)

    def apply(self, batch):
        if self.check():
            return
        results, frame = self.view.act(batch[: self.limit - self.count])
        for a, v, bad in results:
            self.log.append(a)
            self.invalid += int(bad)
            self.state = v
            if a[0] != "done":
                self.count += 1
            if v["severe"]:
                self.exit = "forbidden"
            elif v["win"]:
                self.exit = "success"
            elif a[0] == "done":
                self.exit = "stop"
            elif self.count >= self.limit:
                self.exit = "limit"
        if self.frame == frame:
            self.unchanged += 1
        else:
            self.unchanged = 0
        self.frame = frame
        if not self.exit and self.unchanged >= 5:
            self.exit = "stalled"

    def verdict(self):
        assert self.check()
        return dict(
            tid=self.tid,
            reason=self.exit,
            steps=self.count,
            invalid=self.invalid,
            actions=self.log,
            elapsed=round(time.time() - self.start, 3),
            build=BUILD,
            initial=self.first,
            browser=self.view.version,
            **score(self.tid, self.state, self.count, self.invalid),
        )
