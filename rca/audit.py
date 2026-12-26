"""Verify trial identity and scoring before any data can be exported."""

import argparse
import math
import re
from collections import Counter

from .data import load, speed
from .game import BUCKET, BUILD, Q, score
from .metrics import WEIGHTS
from .roster import HOME, MODELS, TIDS, TOTAL, lane, seats

SUITE = "fbf6a1f3b33253e831c632d9c7d2f31f44961a55838db4428e355435a8e398e5"
REASONS = {"success", "stop", "stalled", "timeout", "limit", "forbidden"}


class InvalidRun(ValueError):
    pass


def require(condition, info):
    if not condition:
        raise InvalidRun(info)


def validate(row, seat, rd, tid, screens):
    tag = f"{seat}/{rd}/{tid}"
    require((row["seat"], row["rd"], row["tid"]) == (seat, rd, tid), tag + " identity")
    require(row["build"] == BUILD, tag + " suite")
    require(re.fullmatch(r"[0-9a-f]{64}", row["initial"]), tag + " initial image hash")
    prev = screens.setdefault(tid, row["initial"])
    require(prev == row["initial"], tag + " first frame differs from other entries")
    require(row["reason"] in REASONS, tag + " reason")
    require(row["ok"] == (row["reason"] == "success"), tag + " success flag")
    require(row["severe"] == (row["reason"] == "forbidden"), tag + " critical action")
    require(0 <= row["steps"] <= BUCKET[tid[0]][0], tag + " action limit")
    require(sum(a[0] != "done" for a in row["actions"]) == row["steps"], tag + " action count")
    require(sum(a[0] == "invalid" for a in row["actions"]) == row["invalid"], tag + " invalid count")
    require(row["errors"] >= row["invalid"], tag + " error counter")
    require(math.isfinite(row["elapsed"]) and row["elapsed"] >= 0, tag + " elapsed time")
    pts = row["points"]
    require(0 <= pts["progress"] <= 20, tag + " partial credit")
    state = dict(
        win=row["ok"],
        severe=row["severe"],
        progress=pts["progress"] / 20,
        errors=row["errors"],
        ads=row["ads"],
    )
    expected = score(tid, state, row["steps"])
    require(expected["points"] == pts and expected["score"] == row["score"], tag + " arithmetic")
    key = seat.rsplit("_", 1)[0]
    require(row["engine"].startswith(MODELS[key]["engine"]), tag + " engine")
    if lane(key) != "guest":
        calls = row["turns"]
        require(sum(m["decoded"] for m in calls) == row["decoded"], tag + " counted tokens")
        require(
            math.isclose(sum(m["decode_s"] for m in calls), row["decode_s"]), tag + " decode duration"
        )
        require(speed(calls) == row["tps"], tag + " decode rate")
        require(
            all(0 <= t["decoded"] <= t["tokens"] and t["decode_s"] >= 0 for t in calls), tag + " timing"
        )
    if lane(key) == "gpu":
        require(
            row["gpu_n"] > 0 and row["gpu_delta"] > 0 and row["gpu_peak"] > 0, tag + " no GPU readings"
        )
        require(row["gpu_method"] in ("WDDM PID", "NVML delta"), tag + " unknown meter")
    return row


def verified(strict=False):
    require(BUILD == SUITE, "unexpected v1 test bundle")
    require(list(Q) == TIDS and {k: v[2] for k, v in BUCKET.items()} == WEIGHTS, "suite mismatch")
    screen = {}
    by_seat = {key: [] for key in seats()}
    rows = set()
    paths = sorted((HOME / "scores").glob("*/*.json"))
    for path in paths:
        seat = path.parent.name
        m = re.fullmatch(r"([123])-([EMR]0[1-8])\.json", path.name)
        require(seat in by_seat and m is not None, "unrecognized result path " + path.name)
        rd, tid = int(m[1]), m[2]
        require((seat, rd, tid) not in rows, "duplicate record")
        rows.add((seat, rd, tid))
        data = load(path)
        require(data is not None, "unreadable record " + path.name)
        by_seat[seat].append(validate(data, seat, rd, tid, screen))
    for seat, records in by_seat.items():
        require(len(set(x["engine"] for x in records)) <= 1, f"{seat}: engine changed")
        require(len(set(x["harness"] for x in records)) <= 1, f"{seat}: harness changed")
        if strict:
            require(len(records) == TOTAL, f"{seat}: missing {TOTAL - len(records)} trials")
    versions = set(r["browser"] for rr in by_seat.values() for r in rr)
    require(len(versions) <= 1, "browser version drift")
    return by_seat


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--strict", action="store_true", help="require every declared seat, task and round")
    args = ap.parse_args()
    rows = verified(args.strict)
    print(
        f"Verified {sum(map(len, rows.values()))} trials, {sum(len(x) == TOTAL for x in rows.values())}/{len(rows)} complete seats"
    )
    print("Bundle:", BUILD)
    print(
        "Identical initial image across all recorded trials per task, distinct tasks:",
        len({r["tid"] for rs in rows.values() for r in rs}),
    )
    print("Reasons:", dict(Counter(r["reason"] for rs in rows.values() for r in rs)))


if __name__ == "__main__":
    main()
