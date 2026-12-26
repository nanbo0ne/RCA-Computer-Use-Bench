"""Fingerprint local model assets without distributing any weights or user paths."""

import argparse
import hashlib
from pathlib import Path

from .data import load, put
from .roster import HOME, LLAMA, MODELS, STRATA, files, lane


def assets(key):
    if MODELS[key]["engine"] == "llama.cpp":
        f, mm = files(key)
        yield "model", f
        yield "vision", mm
        for name in (LLAMA.name, "llama.dll", "mtmd.dll", "ggml-cuda.dll"):
            p = LLAMA.parent / name
            if p.is_file():
                yield "runtime", p
        return
    sc = key == "sc117"
    root = STRATA if sc else STRATA / "Qwen4-Arena-1219"
    cfg = load(root / "strata-sc117-iq3_s.json" if sc else root / "config" / (key + ".json"))
    args = cfg["args"]
    for flag, role in (("--native", "model"), ("--ple-gguf", "PLE")):
        yield role, root / args[args.index(flag) + 1]
    yield "vision", root / cfg["vision"]["mmproj"]
    mtp = root / (args[args.index("--mtp") + 1] if sc else cfg["qwen4_mtp"])
    for p in sorted(mtp.glob("*.bin")):
        yield "MTP", p
    pack = root / args[args.index("--pack") + 1]
    for name in ("dense.bin", "native_experts.txt", "index.txt"):
        p = pack / name
        if p.is_file():
            yield "pack", p
    yield "runtime", root / cfg["exe"]
    yield "runtime", root / cfg["vision"]["exe"]


def digest(p):
    before = p.stat()
    h = hashlib.sha256()
    with p.open("rb", buffering=0) as f:
        while block := f.read(4 * 1024 * 1024):
            h.update(block)
    after = p.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError(f"{p.name} changed during hashing")
    return {"size": before.st_size, "sha256": h.hexdigest()}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--out", type=Path, default=HOME / "artifacts.json")
    args = ap.parse_args()
    keys = args.keys or [k for k in MODELS if lane(k) == "gpu"]
    seen, manifest = {}, {}
    for k in keys:
        if k not in MODELS or lane(k) != "gpu":
            ap.error("expected a local model ID")
        records = []
        for role, p in assets(k):
            p = p.resolve()
            if p not in seen:
                print(k, role, p.name, flush=True)
                seen[p] = digest(p)
            records.append(dict(role=role, file=p.name, **seen[p]))
        manifest[k] = records
        put(args.out, manifest)
    print(
        "Models",
        len(manifest),
        "unique files",
        len(seen),
        "bytes",
        sum(x["size"] for x in seen.values()),
    )


if __name__ == "__main__":
    main()
