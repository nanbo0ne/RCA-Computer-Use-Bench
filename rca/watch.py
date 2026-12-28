"""Build an offline, single-step replay of one or two published trials."""

import argparse
import base64
import hashlib
import json
import time
from pathlib import Path

from .audit import SUITE, require
from .data import load, put
from .game import BUILD, Q, Viewport, score
from .links import linked_template
from .roster import HOME, ROOT, TIDS


def frame_index(frames, image):
    key = hashlib.sha256(image).hexdigest()
    if key not in frames:
        frames[key] = base64.b64encode(image).decode("ascii")
    return key


def rebuild(view, trial, frames, strict):
    tid = trial["tid"]
    start = frame_index(frames, view.reset(tid))
    if strict:
        require(start == trial["initial"], "different first frame; check fonts and browser version")
    sequence = []
    bad = 0
    steps = 0
    state = dict(win=False, progress=0, severe=False, ads=0, errors=0)
    for index, action in enumerate(trial["actions"]):
        events, image = view.act([action])
        [(recorded, state, invalid)] = events
        require(recorded == action, "action did not round-trip")
        if action[0] == "scroll" or (
            action[0] == "key"
            and action[1] in {"Space", "ArrowDown", "ArrowUp", "PageDown", "PageUp", "Home", "End"}
        ):
            time.sleep(0.30)
            image = view.call(view.page.screenshot)
        if state["win"] or state["severe"] or action[0] == "done":
            require(index + 1 == len(trial["actions"]), "unexpected termination")
        steps += int(action[0] != "done")
        bad += int(invalid)
        sequence.append(
            dict(
                a=action,
                frame=frame_index(frames, image),
                errors=state["errors"] + bad,
                ads=state["ads"],
                progress=round(state["progress"] * 100),
            )
        )
    computed = dict(steps=steps, invalid=bad, **score(tid, state, steps, bad))
    require(
        all(trial[k] == v for k, v in computed.items()), "playback differs from the original verdict"
    )
    return dict(
        start=start,
        sequence=sequence,
        **{k: trial[k] for k in ("seat", "rd", "reason", "score", "steps", "ok")},
    )


def render(tid, entries, folder, out, strict=True):
    require(BUILD == SUITE, "unexpected task suite")
    summary = load(folder / "summary.json")
    require(summary and summary["build"] == SUITE, "incompatible report")
    lookup = {r["id"]: r for r in summary["seats"]}
    trials = load(folder / "traces.json")
    selected = []
    for seat, rd in entries:
        rows = [t for t in trials if (t["seat"], t["rd"], t["tid"]) == (seat, rd, tid)]
        require(len(rows) == 1 and seat in lookup, f"missing or duplicate trial for {seat}/{rd}/{tid}")
        selected.append(rows[0])
    frames = {}
    items = []
    view = Viewport()
    try:
        for trial in selected:
            item = rebuild(view, trial, frames, strict)
            model = lookup[trial["seat"]]
            item.update(name=model["name"], effort=model["effort"], quant=model["quant"])
            items.append(item)
    finally:
        view.close()
    data = dict(tid=tid, question=Q[tid], strict=strict, items=items, frames=frames)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace(
        "<", "\\u003c"
    )
    template = linked_template("watch.html")
    put(out, template.replace("/*REPLAY*/null", text).encode())
    print("Verified", len(items), "trials,", len(frames), "distinct frames.", out)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tid", choices=TIDS)
    cli.add_argument("seat")
    cli.add_argument("compare", nargs="?")
    cli.add_argument("--round", choices=(1, 2, 3), type=int, default=1)
    cli.add_argument("--other-round", choices=(1, 2, 3), type=int)
    cli.add_argument("--from-dir", type=Path, default=ROOT / "results")
    cli.add_argument("--out", type=Path, default=HOME / "watch.html")
    cli.add_argument("--ignore-image-hash", action="store_true")
    a = cli.parse_args()
    entries = [(a.seat, a.round)]
    if a.compare:
        entries.append((a.compare, a.other_round or a.round))
    render(a.tid, entries, a.from_dir, a.out, not a.ignore_image_hash)


if __name__ == "__main__":
    main()
