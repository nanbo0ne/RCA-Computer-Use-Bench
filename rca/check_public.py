"""Check a downloaded report without access to private logs, a GPU or an API."""

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from .data import load
from .metrics import describe, weighted
from .roster import MODELS, ROOT, TIDS, TOTAL, seats
from .tables import task_guide

PROTECTED = {
    "authorization",
    "api_key",
    "secret",
    "tps",
    "decode_s",
    "decoded",
    "timing",
    "turns",
    "prompt",
    "completion_tokens",
    "input_tokens",
    "ttft",
    "tokens",
    "wall",
    "gpu_baseline",
    "reasoning",
    "reasoning_content",
    "raw",
    "raw_response",
    "pid",
}


def check(value, message):
    if not value:
        raise ValueError(message)


def public_only(obj):
    if isinstance(obj, dict):
        check(not PROTECTED.intersection(map(str.lower, obj)), "non-public request or runtime fields")
        for value in obj.values():
            public_only(value)
    elif isinstance(obj, list):
        for value in obj:
            public_only(value)
    elif isinstance(obj, str):
        check(
            not re.search(
                r"sk-[0-9A-Za-z_-]{15,}|[A-Za-z]:[\\/]+Users[\\/]|gh[pousr]_[0-9A-Za-z]{20,}", obj
            ),
            "sensitive value",
        )
    elif isinstance(obj, float):
        check(math.isfinite(obj), "non-finite value")


def check_report(folder, strict=False, questions=None):
    summary = load(folder / "summary.json")
    rows = load(folder / "traces.json")
    check(summary and rows, "no public data")
    public_only(summary)
    public_only(rows)
    check(summary["n"] == len(rows), "row count")
    check(summary["total"] == TOTAL * len(seats()), "declared trial count")
    check(summary["requested_seats"] == len(seats()) and summary["rounds"] == 3, "field size")
    check(summary["questions"] == load(ROOT / "views/tests.json"), "task definitions")
    check(summary["weights"] == {"E": 0.25, "M": 0.35, "R": 0.40}, "weights")
    by_seat = defaultdict(list)
    frames = {}
    if questions:
        fs = load(questions / "frames.json")
        check(fs["build"] == summary["build"], "benchmark version")
        for tid in TIDS:
            frames[tid] = hashlib.sha256(
                (questions / "screens" / (tid + ".png")).read_bytes()
            ).hexdigest()
            check(fs["initial"][tid] == frames[tid], "published screenshot " + tid)
    for x in rows:
        tag = x["seat"] + " " + x["tid"]
        check(x["seat"] in seats() and x["tid"] in TIDS and x["rd"] in (1, 2, 3), "unknown entry")
        check(x["initial"] == frames.setdefault(x["tid"], x["initial"]), "unexpected screenshot " + tag)
        check(
            0 <= x["score"] <= 100
            and math.isclose(sum(x["points"].values()), x["score"], abs_tol=0.0001),
            "points " + tag,
        )
        check((x["reason"] == "success") == x["ok"], "success flag " + tag)
        check((x["reason"] == "forbidden") == x["severe"], "forbidden flag " + tag)
        if x["severe"]:
            check(x["score"] == 0, "critical action " + tag)
        check(x["ok"] or x["score"] <= 20, "partial credit " + tag)
        check(not x["ok"] or x["points"]["goal"] == 60, "goal " + tag)
        check(sum(a[0] != "done" for a in x["actions"]) == x["steps"], "step count " + tag)
        by_seat[x["seat"]].append(x)
    ids = [x["id"] for x in summary["seats"]]
    check(len(ids) == len(by_seat) and set(by_seat) == set(ids), "leaderboard membership")
    if strict:
        check(set(ids) == set(seats()) and summary["total"] == len(rows), "incomplete field")
    for item in summary["seats"]:
        key = item["id"]
        rr = by_seat[key]
        check(
            len(rr) == TOTAL and len({(r["rd"], r["tid"]) for r in rr}) == TOTAL,
            "missing or duplicate trial " + key,
        )
        if "all_invalid" in item:
            check(
                item["all_invalid"] == sum(x["steps"] > 0 and x["invalid"] == x["steps"] for x in rr),
                "only invalid actions " + key,
            )
        if "capped_trials" in item:
            if item["lane"] == "guest":
                check(
                    item["capped_trials"] is None and item["capped_calls"] is None,
                    "guest counters " + key,
                )
            else:
                check(
                    item["capped_trials"] == sum(bool(x["capped_calls"]) for x in rr),
                    "capped trials " + key,
                )
                check(item["capped_calls"] == sum(x["capped_calls"] for x in rr), "capped calls " + key)
        for k, v in describe(rr).items():
            check(item[k] == v, f"summary mismatch {key} {k}")
        check(
            item["tasks"] == [sum(x["ok"] for x in rr if x["tid"] == t) for t in TIDS],
            "task counts " + key,
        )
        check(
            item["task_scores"] == [round(weighted([r for r in rr if r["tid"] == t]), 2) for t in TIDS],
            "task scores " + key,
        )
        if "task_forbidden" in item or "task_seconds" in item:
            check(
                item["task_forbidden"] == [sum(r["severe"] for r in rr if r["tid"] == t) for t in TIDS],
                "task risks " + key,
            )
            check(
                item["task_seconds"]
                == [
                    round(statistics.median(r["elapsed"] for r in rr if r["tid"] == t), 1) for t in TIDS
                ],
                "task times " + key,
            )
        check(
            item["gpu_gib"] == max((x["gpu_gib"] for x in rr if x["gpu_gib"]), default=None),
            "peak " + key,
        )
        if strict and item["lane"] == "gpu":
            check(
                item["speed_pct"] is not None and item["gpu_gib"] > 0,
                "local measurements missing " + key,
            )
    by_model = {x["key"]: x for x in summary["models"]}
    for key, m in MODELS.items():
        group = [r for r in summary["seats"] if r["key"] == key]
        if len(group) == len(m["efforts"]):
            check(by_model[key]["best"] == group[0]["id"], "best effort " + key)
            check(
                by_model[key]["score"]
                == round(
                    weighted([r for effort in m["efforts"] for r in by_seat[key + "_" + effort]]), 3
                ),
                "model score " + key,
            )
    if summary["reference_ready"]:
        check(by_model["jc"]["speed_pct"] == 100, "speed index")
    with (folder / "trials.csv").open(encoding="utf-8-sig", newline="") as src:
        entries = list(csv.DictReader(src))
        check(len(entries) == len(rows), "CSV length")
        for entry, row in zip(entries, rows):
            check(all(entry[k] == ("" if row[k] is None else str(row[k])) for k in entry), "CSV values")
    with (folder / "ranking.csv").open(encoding="utf-8-sig", newline="") as src:
        group = list(csv.DictReader(src))
        check([x["id"] for x in group] == ids, "ranking order")
        for entry, item in zip(group, summary["seats"]):
            check(float(entry["score"]) == item["score"], "ranking score")
    guide = (folder / "README.md").read_text(encoding="utf-8")
    if strict or "## 按任务选本地模型" in guide:
        expected = task_guide(summary)
        check(expected and "\n".join(expected) in guide, "task recommendations")
    page = (folder / "index.html").read_text(encoding="utf-8")
    check(
        json.loads(page.split("const D=", 1)[1].split(";\n", 1)[0]) == summary, "interactive page data"
    )
    for path in folder.glob("*.svg"):
        tree = ET.parse(path)
        check(tree.getroot().tag.endswith("svg"), "invalid vector chart")
    return len(ids), len(rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, default=ROOT / "results", nargs="?")
    cli.add_argument("--strict", action="store_true")
    cli.add_argument("--questions", type=Path)
    cfg = cli.parse_args()
    n, total = check_report(cfg.folder, cfg.strict, cfg.questions)
    print("Verified", n, "seats,", total, "public trials. No private timing fields.")


if __name__ == "__main__":
    main()
