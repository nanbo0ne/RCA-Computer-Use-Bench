"""Independently check public action traces using the v1 fixture, without calling an LLM."""

import hashlib
import json
import time
from argparse import ArgumentParser
from pathlib import Path

from .audit import SUITE, require, verified
from .data import load, put
from .game import BUILD, Viewport, score
from .roster import HOME, TIDS


def replay_inputs(view, actions):
    """Let browser-native scrolling finish before the next pointer target.

    A fast replay has no model latency between decisions. Space and cursor keys
    can animate the viewport for several frames even in reduced-motion mode.
    This wait never calls the fixture clock and never changes the live runs.
    """
    pending = []
    result = []
    for i, action in enumerate(actions):
        pending.append(action)
        scroll = action[0] == "scroll" or (
            action[0] == "key"
            and action[1] in ("Space", "ArrowDown", "ArrowUp", "PageDown", "PageUp", "Home", "End")
        )
        if scroll or i == len(actions) - 1:
            part, _ = view.act(pending)
            result.extend(part)
            if part[-1][1]["win"] or part[-1][1]["severe"] or part[-1][0][0] == "done":
                break
            pending = []
            if scroll and i < len(actions) - 1:
                time.sleep(0.30)
    return result


def replay(view, row, check_frame=True):
    tid = row["tid"]
    require(tid in TIDS, "unknown task")
    image = view.reset(tid)
    if check_frame:
        require(hashlib.sha256(image).hexdigest() == row["initial"], "first-frame mismatch")
    if row["actions"]:
        result = replay_inputs(view, row["actions"])
        require(len(result) == len(row["actions"]), "extra actions after terminal state")
        bad = sum(int(z[2]) for z in result)
        v = result[-1][1]
    else:
        bad = 0
        v = dict(win=False, progress=0, severe=False, ads=0, errors=0)
    steps = sum(a[0] != "done" for a in row["actions"])
    return dict(steps=steps, invalid=bad, **score(tid, v, steps, bad))


def verify_trace(rows, check_frame=True, cache=None, progress=False):
    require(BUILD == SUITE, "unexpected bundle")
    view = Viewport()
    failures = []
    unique = {}
    replayed = 0
    try:
        for i, row in enumerate(rows):
            identity = (BUILD, view.version, check_frame, row["tid"], row["initial"], row["actions"])
            key = hashlib.sha256(json.dumps(identity, separators=(",", ":")).encode()).hexdigest()
            path = (cache / f"{key}.json") if cache else None
            try:
                if key not in unique:
                    previous = load(path) if path else None
                    if previous is None:
                        previous = replay(view, row, check_frame)
                        replayed += 1
                        if path:
                            put(path, previous)
                    unique[key] = previous
                computed = unique[key]
                bad = [k for k in computed if computed[k] != row[k]]
                require(not bad, "different " + ", ".join(bad))
            except Exception as exc:
                failures.append((row["seat"], row["rd"], row["tid"], str(exc)[:150]))
            if progress and (i + 1) % 100 == 0:
                print("checked", i + 1, "distinct", len(unique), "mismatches", len(failures), flush=True)
    finally:
        view.close()
    return dict(trials=len(rows), unique=len(unique), fresh=replayed, failures=failures)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "file", nargs="?", type=Path, help="traces.json, defaults to local private trials"
    )
    parser.add_argument(
        "--ignore-image-hash",
        action="store_true",
        help="only check behavior, useful with different fonts",
    )
    parser.add_argument(
        "--cache", action="store_true", help="reuse local checks for identical action traces"
    )
    parser.add_argument("--seat", action="append")
    args = parser.parse_args()
    rows = load(args.file) if args.file else [r for rr in verified().values() for r in rr]
    if args.seat:
        rows = [r for r in rows if r["seat"] in args.seat]
    require(rows, "no matching trials")
    stats = verify_trace(
        rows, not args.ignore_image_hash, HOME / "replay-cache-v2" if args.cache else None, True
    )
    print("Replayed:", {k: v for k, v in stats.items() if k != "failures"})
    put(HOME / "replay-check.json", stats)
    if stats["failures"]:
        print(stats["failures"][:8])
        raise SystemExit("Mismatched trials: " + str(len(stats["failures"])))
    print("All final states and scores match.")


if __name__ == "__main__":
    main()
