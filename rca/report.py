"""Export a strict, allow-listed result set. Incomplete seats never enter rankings."""

import argparse
import csv
import io
import json
import math
import statistics
from pathlib import Path

from .audit import require, verified
from .data import put
from .game import BUILD, Q
from .metrics import WEIGHTS, decode_rate, describe, rounded, weighted
from .roster import HOME, MODELS, ROOT, TIDS, TOTAL, lane, seats

N_TRIALS = TOTAL * len(seats())
SHORT = {
    "jc": "Qwen3.8 27B · J",
    "q9": "Qwen3.5 9B",
    "devin": "Qwen4 · Devin",
    "stock": "Qwen4 · Official",
    "iq3": "Qwen3.8 27B · IQ3",
    "sc117": "SC117 · Flash Next",
    "muse": "Muse-Glimmer 1.5",
    "museu": "Muse · OpenUncensored",
    "chimera": "Chimera v1.1",
    "scarlet": "ScarletKc 2.0",
    "flash": "DeepSeek V4.1 Flash",
}
COLORS = {"8GB": "#097A73", "16GB": "#2567C9", "16GB+": "#6652B5", "在线": "#AF5A19", "特邀": "#3D677A"}
FIELDS = [
    "seat",
    "rd",
    "tid",
    "score",
    "ok",
    "reason",
    "steps",
    "errors",
    "ads",
    "invalid",
    "severe",
    "elapsed",
    "gpu_gib",
    "board_gib",
    "speed_pct",
    "capped_calls",
    "engine",
    "initial",
]


def gib(x):
    return round(x / 1024, 2) if x else None


def speed_pct(rows, ref):
    speed = decode_rate(rows)
    return round(100 * speed / ref, 1) if ref and speed else None


def caps(x):
    return sum(turn.get("finish") == "length" for turn in x["turns"]) if "turns" in x else None


def public_trial(x, ref):
    # Explicit keys only. Do not pass through prompts, secrets, transcripts, timing
    # counters, absolute throughput, paths, raw engine logs, or internal identifiers.
    row = {k: x[k] for k in FIELDS if k in x and k not in {"gpu_gib", "board_gib", "speed_pct"}}
    row.update(
        gpu_gib=gib(x.get("gpu_delta")),
        board_gib=gib(x.get("gpu_peak")),
        speed_pct=speed_pct([x], ref),
        capped_calls=caps(x),
        points=x["points"],
        actions=x["actions"],
    )
    return row


def summarize(seat, rr, ref):
    k, effort = seat.rsplit("_", 1)
    m = MODELS[k]
    summary = describe(rr)
    summary.update(
        id=seat,
        key=k,
        name=m["name"],
        short=SHORT.get(k, m["name"]),
        tier=m["tier"],
        quant=m["quant"],
        engine=rr[0]["engine"],
        lane=lane(k),
        effort=effort,
        speed_pct=speed_pct(rr, ref),
        all_invalid=sum(x["steps"] > 0 and x["invalid"] == x["steps"] for x in rr),
        capped_trials=sum(bool(caps(x)) for x in rr) if lane(k) != "guest" else None,
        capped_calls=sum(caps(x) or 0 for x in rr) if lane(k) != "guest" else None,
        gpu_gib=gib(max(x.get("gpu_delta", 0) for x in rr)),
        board_gib=gib(max(x.get("gpu_peak", 0) for x in rr)),
        gpu_method=sorted({x["gpu_method"] for x in rr if x.get("gpu_method")}),
        median_s=round(statistics.median(x["elapsed"] for x in rr), 1),
        p90_s=round(sorted(x["elapsed"] for x in rr)[math.ceil(0.9 * len(rr)) - 1], 1),
        tasks=[sum(x["ok"] for x in rr if x["tid"] == t) for t in TIDS],
        task_forbidden=[sum(x["severe"] for x in rr if x["tid"] == t) for t in TIDS],
        task_seconds=[
            round(statistics.median(x["elapsed"] for x in rr if x["tid"] == t), 1) for t in TIDS
        ],
        task_scores=[rounded(weighted([x for x in rr if x["tid"] == t]), 2) for t in TIDS],
    )
    return summary


def ranking(entry):
    return (-entry["score"], -entry["ok"], entry["forbidden"], -entry["full"], entry["id"])


def build_dataset(grouped):
    complete = {s: rr for s, rr in grouped.items() if len(rr) == TOTAL}
    require(complete, "No completed seats to publish")
    # One pooled time-normalized rate over the four complete JC efforts.
    base = [r for e in MODELS["jc"]["efforts"] for r in complete.get("jc_" + e, [])]
    ref = decode_rate(base) if len(base) == TOTAL * len(MODELS["jc"]["efforts"]) else None
    winners = []
    summary = sorted([summarize(s, rr, ref) for s, rr in complete.items()], key=ranking)
    trials = []
    for seat, rr in sorted(complete.items()):
        trials.extend(public_trial(row, ref) for row in rr)
    for key, m in MODELS.items():
        my = [x for x in summary if x["key"] == key]
        if len(my) < len(m["efforts"]):
            continue
        rows = [r for e in m["efforts"] for r in complete[key + "_" + e]]
        winners.append(
            dict(
                key=key,
                best=my[0]["id"],
                score=rounded(weighted(rows), 3),
                speed_pct=speed_pct(rows, ref),
                gpu_gib=gib(max(r.get("gpu_delta", 0) for r in rows)),
            )
        )
    models = sorted(
        winners, key=lambda item: next(i for i, x in enumerate(summary) if x["id"] == item["best"])
    )
    metadata = {
        "build": BUILD,
        "v": "1.0",
        "rounds": 3,
        "weights": WEIGHTS,
        "screen": "1280 × 832",
        "browser": trials and next(iter(complete.values()))[0]["browser"],
        "n": len(trials),
        "total": N_TRIALS,
        "requested_seats": len(seats()),
        "reference_ready": ref is not None,
        "reference": "JonathanColetti Qwen3.8-27B Uncensored Q5_K_M · MTP",
        "questions": Q,
        "models": models,
        "seats": summary,
    }
    return metadata, trials


def table_bytes(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8-sig")


def export(out, partial=False):
    grouped = verified(strict=not partial)
    data, rows = build_dataset(grouped)
    out.mkdir(parents=True, exist_ok=True)
    put(out / "summary.json", data)
    put(out / "trials.csv", table_bytes(rows))
    put(out / "traces.json", rows)
    from .charts import charts

    charts(data, out)
    from .tables import make_tables

    make_tables(data, out)
    template = (ROOT / "views/report.html").read_text("utf-8-sig")
    encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    page = template.replace("/*RESULTS*/null", encoded)
    put(out / "index.html", page.encode())
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true", help="only export complete 72-trial seats")
    parser.add_argument("--out", type=Path, default=HOME / "public")
    cfg = parser.parse_args()
    data = export(cfg.out, cfg.partial)
    print("Exported", data["n"], "trials,", len(data["seats"]), "seats to", cfg.out)


if __name__ == "__main__":
    main()
