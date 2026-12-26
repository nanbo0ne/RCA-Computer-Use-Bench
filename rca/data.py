"""Local private run storage. Publish only the redacted exporter output."""

import json
import os
import statistics as st
import threading
import time
from functools import lru_cache
from pathlib import Path

from .metrics import Estimates, rounded, weighted
from .roster import HOME, MODELS, TIDS, TOTAL, lane, seats


def put(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = (
        obj
        if isinstance(obj, bytes)
        else json.dumps(obj, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
    )
    tmp = path.with_suffix(".%s-%s.tmp" % (os.getpid(), threading.get_ident()))
    tmp.write_bytes(buf)
    for _ in range(8):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.035)
    os.replace(tmp, path)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text("utf-8-sig"))
    except (ValueError, OSError):
        return default


def live(worker, **fields):
    p = HOME / "state" / (worker + ".json")
    current = load(p, {})
    current.update(fields, ts=time.time(), worker=worker)
    put(p, current)


def resultfile(seat, rd, tid):
    assert seat in seats() and tid in TIDS and 1 <= rd <= 3
    return HOME / "scores" / seat / f"{rd}-{tid}.json"


def mean(xs):
    return round(st.fmean(xs), 3) if xs else None


def speed(xs):
    t = sum(x.get("decode_s") or 0 for x in xs)
    return round(sum((x.get("decoded") or 0) for x in xs) / t, 3) if t else None


def stats(records):
    n = len(records)
    return dict(
        n=n,
        score=rounded(weighted(records), 3),
        ok=sum(int(x["ok"]) for x in records),
        error=sum(int(x.get("severe", False)) for x in records),
        elapsed=mean([x["elapsed"] for x in records]),
        tps=speed(records),
        peak=max([x.get("gpu_peak") or 0 for x in records] + [0]),
        delta=max([x.get("gpu_delta") or 0 for x in records] + [0]),
    )


@lru_cache(maxsize=10000)
def read_result(path, stamp):
    return load(path)


def outcomes():
    out = {s: [] for s in seats()}
    for f in (HOME / "scores").glob("*/*.json"):
        if f.parent.name not in out:
            continue
        r = read_result(f, f.stat().st_mtime_ns)
        if r and "score" in r:
            out[f.parent.name].append(r)
    return out


def snapshot():
    rs = outcomes()
    timing = Estimates(rs)
    workers = [r for p in (HOME / "state").glob("*.json") if (r := load(p))]
    now = time.time()
    rows = []
    for k, v in MODELS.items():
        allrows = [r for e in v["efforts"] for r in rs[k + "_" + e]]
        rows.append(
            dict(
                id=k,
                name=v["name"],
                tier=v["tier"],
                quant=v["quant"],
                engine=v["engine"],
                lane=lane(k),
                total=len(v["efforts"]) * TOTAL,
                **stats(allrows),
                efforts=[
                    dict(name=e, eta=timing.remaining(k, e), **stats(rs[k + "_" + e]))
                    for e in v["efforts"]
                ],
            )
        )
    return dict(
        now=now,
        workers=workers,
        rows=rows,
        total=sum(x["total"] for x in rows),
        n=sum(x["n"] for x in rows),
        flags=[k.name for k in (HOME / "control").glob("pause*")],
    )
