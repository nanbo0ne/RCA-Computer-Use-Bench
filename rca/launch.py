"""Run a queue on one local GPU. Does not reconfigure installed services."""

import argparse
import contextlib
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

from .data import live, load, put, resultfile
from .dsh import stop_tree
from .game import BUILD
from .gpu import Device, Meter
from .prepare import quiet_windows, validate_executable
from .roster import HOME, LLAMA, LLM_PORT, MODELS, STRATA, TIDS, files, lane
from .run import Backend, attach, run_seats
from .warmup import visual_probe

LOCAL = [k for k in MODELS if lane(k) == "gpu"]
CACHE = {"devin": "auto", "stock": "auto", "sc117": "auto"}


def cache_size(value):
    if value == "auto":
        return value
    if str(value).isdigit() and int(value) > 0:
        return int(value)
    raise argparse.ArgumentTypeError("expected auto or a positive number of expert slots")


def check_cache_resume(key, slots, directory):
    """Do not combine measurements from different expert placements in one seat."""
    scored = sorted((HOME / "scores").glob(key + "_*/*.json"))
    if not scored:
        return
    old = load(directory / "profile.json", {}).get("args", [])
    previous = old[old.index("--expert-cache") + 1] if "--expert-cache" in old else None
    if str(slots) != previous:
        raise ValueError(
            f"{key} uses --expert-cache {previous} in this run. Use a separate RCA_RUN_DIR for --slots {slots}."
        )


def local_env(directory):
    env = {
        k: v
        for k, v in os.environ.items()
        if not any(
            x in k.upper() for x in ("_KEY", "TOKEN", "PASSWORD", "_SECRET", "DEEPSEEK", "API_KEY")
        )
    }
    env.update(
        PYTHONUTF8="1",
        PYTHONDONTWRITEBYTECODE="1",
        HF_HUB_OFFLINE="1",
        NO_PROXY="localhost,127.0.0.1",
        CUDA_VISIBLE_DEVICES="0",
    )
    return env


def llama_cmd(key, use_mtp):
    f, projector = files(key)
    cmd = [
        str(LLAMA),
        "-m",
        str(f),
        "--mmproj",
        str(projector),
        "--host",
        "127.0.0.1",
        "--port",
        str(LLM_PORT),
        "-ngl",
        "999",
        "-c",
        "32768",
        "-np",
        "1",
        "--no-webui",
        "--fit",
        "off",
        "--jinja",
        "--reasoning-format",
        "deepseek",
        "--alias",
        key,
        "-fa",
        "on",
    ]
    if use_mtp:
        cmd += ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"]
    return cmd


def strata_config(key, directory, slots):
    q4 = key != "sc117"
    root = STRATA / "Qwen4-Arena-1219" if q4 else STRATA
    owner = root / "config" / (key + ".json") if q4 else root / "strata-sc117-iq3_s.json"
    cfg = load(owner)
    if not cfg:
        raise FileNotFoundError(f"Strata profile absent: {owner.name}")

    def absolute(s):
        value = (root / s).resolve()
        if not value.exists():
            raise FileNotFoundError(f"Strata asset missing: {value.name}")
        return str(value)

    for name in ["exe", "cwd", "tokenizer", "qwen4_mtp"]:
        if name in cfg:
            cfg[name] = absolute(cfg[name])
    cfg["lib_dirs"] = [absolute(p) for p in cfg.get("lib_dirs", [])]
    for name in ("exe", "mmproj", "model"):
        cfg["vision"][name] = absolute(cfg["vision"][name])
    # The canonical 1280 x 832 image can exceed 1024 visual tokens.
    cfg["vision"]["max_tokens"] = 1536
    args = cfg["args"]
    for flag in ["--pack", "--native", "--ple-gguf", "--native-dense-gguf", "--expert-profile", "--mtp"]:
        if flag in args:
            idx = args.index(flag) + 1
            args[idx] = absolute(args[idx])
    for flag, value in {"--max-context": 32768, "--expert-cache": slots}.items():
        if flag in args:
            args[args.index(flag) + 1] = str(value)
        else:
            args.extend([flag, str(value)])
    # Work with a copy so the engine cannot update the user's expert profile.
    if "--expert-profile" in args:
        idx = args.index("--expert-profile") + 1
        local = directory / "expert-profile.bin"
        put(local, Path(args[idx]).read_bytes())
        args[idx] = str(local)
    if "--resident-experts" in args:
        args.remove("--resident-experts")
    cfg.update(host="127.0.0.1", port=LLM_PORT, parallel=1, gpu=0, log=str(directory / "engine.log"))
    profile = directory / "profile.json"
    put(profile, cfg)
    meta = load(Path(cfg["exe"]).with_name("BUILD.json"), {})
    engine = "Strata {} CUDA {}".format(meta.get("version", "?"), meta.get("cuda", "?"))
    python = sys.executable if q4 else absolute("python/python.exe")
    cmd = [
        python,
        "-B",
        "-X",
        "utf8",
        "-m",
        "serve.server",
        "--engine",
        "strata",
        "--config",
        str(profile),
        "--host",
        "127.0.0.1",
        "--port",
        str(LLM_PORT),
        "--offline",
    ]
    return cmd, root / "terminal" if q4 else root, cfg["model_name"], engine


def ensure_free():
    with socket.socket() as sock:
        if os.name == "nt":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        sock.bind(("127.0.0.1", LLM_PORT))


def wait_model(proc, alias, key, limit):
    start = time.monotonic()
    with requests.Session() as sess:
        sess.trust_env = False
        while time.monotonic() - start < limit:
            if proc.poll() is not None:
                raise RuntimeError(f"Local engine stopped: 0x{proc.returncode & 0xFFFFFFFF:08x}")
            try:
                r = sess.get(f"http://127.0.0.1:{LLM_PORT}/v1/models", timeout=5)
                if r.ok and any(m["id"] == alias for m in r.json()["data"]):
                    if MODELS[key]["engine"] == "Strata":
                        return
                    check = sess.get(f"http://127.0.0.1:{LLM_PORT}/health", timeout=5)
                    if check.ok and check.json().get("status") == "ok":
                        return
            except (requests.RequestException, ValueError, KeyError):
                pass
            live("local", stage=f"加载模型 · {int(time.monotonic() - start)} 秒", phase="loading")
            time.sleep(2)
    raise TimeoutError(f"engine warmup exceeded {limit} s")


@contextlib.contextmanager
def engine(key, slots=None, limit=900):
    directory = HOME / "engines" / key
    directory.mkdir(exist_ok=True, parents=True)
    ensure_free()
    env = local_env(directory)
    model = MODELS[key]
    is_llama = model["engine"] == "llama.cpp"
    if is_llama:
        validate_executable(LLAMA)
        cmd, cwd, alias = llama_cmd(key, model["mtp"]), LLAMA.parent, key
    else:
        if slots is None:
            slots = CACHE[key]
        check_cache_resume(key, slots, directory)
        cmd, cwd, alias, label = strata_config(key, directory, slots)
        user = directory / "private"
        user.mkdir(exist_ok=True)
        env.update(APPDATA=str(user), LOCALAPPDATA=str(user))
    live(
        "local",
        key=key,
        stage="加载模型",
        phase="loading",
        engine=model["engine"],
        done=False,
        retired=False,
        step=0,
        tid=None,
        effort=None,
        rd=None,
        tps=None,
        frame=None,
        gpu=None,
    )
    device = Device()
    try:
        baseline = device.used()
    finally:
        device.close()
    log = directory / f"server-{int(time.time())}.log"
    with log.open("wb") as out:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            creationflags=quiet_windows(),
        )
        meter = None
        try:
            print(f"Starting {key}, pid={proc.pid}, see {log.name}", flush=True)
            wait_model(proc, alias, key, limit)
            if is_llama:
                backend, meter = attach(key, proc.pid, baseline)
            else:
                backend, meter = Backend(key, alias, engine=label), Meter(proc.pid, baseline)
            live("local", stage="检查视觉输入与思考档", phase="loading")
            visual_probe(backend, directory)
            yield backend, meter
        finally:
            if meter:
                meter.close()
            stop_tree(proc)


def complete(key):
    for effort in MODELS[key]["efforts"]:
        seat = key + "_" + effort
        for rd in (1, 2, 3):
            for tid in TIDS:
                row = load(resultfile(seat, rd, tid))
                if not row:
                    return False
                if (row["seat"], row["rd"], row["tid"], row["build"]) != (seat, rd, tid, BUILD):
                    raise ValueError(f"wrong record for {seat}/{rd}/{tid}")
    return True


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("models", nargs="+", choices=LOCAL)
    cli.add_argument(
        "--slots",
        type=cache_size,
        help="Strata expert slots or auto, use a separate run directory for comparisons",
    )
    cli.add_argument("--startup", type=int, default=900)
    cli.add_argument("--check", action="store_true", help="Check assets without loading weights")
    cli.add_argument(
        "--continue-on-error", action="store_true", help="Keep failures for later inspection"
    )
    args = cli.parse_args()
    failed = []
    for key in args.models:
        if args.check:
            if key in CACHE:
                values = strata_config(key, HOME / "preflight" / key, args.slots or CACHE[key])
                print(key, values[2:])
            else:
                print(key, *[f.name for f in files(key)])
                validate_executable(LLAMA)
            continue
        if complete(key):
            print("Already complete", key)
            continue
        if (HOME / "control/pause-local").is_file():
            break
        try:
            with engine(key, args.slots, args.startup) as (backend, meter):
                if not run_seats(key, backend, meter):
                    live("local", stage="本地队列已暂停", phase="paused", tps=None)
                    break
            if not complete(key):
                raise RuntimeError(f"missing results for {key}")
        except Exception as e:
            name = type(e).__name__
            print(f"Engine failure {key} {name}: {e}", flush=True)
            live("local", key=key, stage="需要检查 · " + name, phase="error", tps=None)
            failed.append(key)
            if not args.continue_on_error:
                raise
        time.sleep(2)
    if failed:
        raise SystemExit("Pending: " + ",".join(failed))


if __name__ == "__main__":
    main()
