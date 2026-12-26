"""Publish the synthetic initial screens and the human-readable fixed task list."""

import argparse
import hashlib
from pathlib import Path

from .data import load, put
from .game import BUCKET, BUILD, Q
from .roster import HOME, TIDS


def export(out):
    screens = {}
    for tid in TIDS:
        f = HOME / "qa" / f"{tid}.png"
        if not f.is_file():
            raise FileNotFoundError("First run python -m tests.referee")
        data = f.read_bytes()
        image_hash = hashlib.sha256(data).hexdigest()
        for baseline in (HOME / "scores").glob(f"*/1-{tid}.json"):
            row = load(baseline)
            if not row or row["initial"] != image_hash or row["build"] != BUILD:
                raise ValueError("Screen or browser mismatch: " + tid)
        screens[tid] = image_hash
        put(out / "screens" / f"{tid}.png", data)
    put(out / "frames.json", dict(build=BUILD, initial=screens))
    md = [
        "# 24 道公开题目",
        "",
        "这里逐字列出模型收到的任务目标。点题号可查看发给模型的原始 PNG，所有参赛配置和轮次按相同顺序做题。参考步数只用于事后判分。更短的正确路径也能得满分。",
        "",
        "运行 [本机练习场](../REPRODUCE.md) 可以自己试做。完整的模拟交互与判定条件在 [arena.js](../views/arena.js)。",
        "",
    ]
    for key, title in [("E", "初级控件"), ("M", "动态交互"), ("R", "拟真页面")]:
        steps, seconds, weight = BUCKET[key]
        md.extend(
            [
                f"## {key}　{title}　{weight:.0%}",
                "",
                f"每题最多 {steps} 个动作，限时 {seconds} 秒。",
                "",
                "| 题面 | 任务目标 | 参考步数 |",
                "|---|---|---:|",
            ]
        )
        for tid in TIDS:
            if not tid.startswith(key):
                continue
            test = Q[tid]
            md.append(f"| [{tid} {test['title']}](screens/{tid}.png) | {test['text']} | {test['ref']} |")
        md.append("")
    md.append(
        "[全部首屏 SHA-256](frames.json) · [题面 JSON](../views/tests.json) · [计分方法](../METHODOLOGY.md)"
    )
    put(out / "README.md", ("\n".join(md) + "\n").encode())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HOME / "questions")
    export(ap.parse_args().out)
