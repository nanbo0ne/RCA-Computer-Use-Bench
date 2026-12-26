"""Prepare a private, complete copy of the Windows CUDA runtime. No global installs."""

import argparse
import ctypes
import filecmp
import os
import shutil
import subprocess
from pathlib import Path

from .roster import HOME, LLAMA

LM = Path.home() / ".lmstudio/extensions/backends"
ENGINE = LM / "llama.cpp-win-x86_64-nvidia-cuda12-avx2-2.90.0"
VENDOR = LM / "vendor/win-llama-cuda12-vendor-v2"
CUDA12 = ("cudart64_12.dll", "cublas64_12.dll", "cublasLt64_12.dll")


def quiet_windows():
    if os.name == "nt":
        # Do not leave unattended runs blocked behind system loader error dialogs.
        ctypes.windll.kernel32.SetErrorMode(0x8003)
        return subprocess.CREATE_NO_WINDOW
    return 0


def validate_executable(exe):
    if not exe.is_file():
        raise FileNotFoundError(f"{exe.name} not found, see python -m rca.prepare --help")
    if (
        os.name == "nt"
        and (exe.parent / "libomp.dll").exists()
        and (exe.parent / "ggml-cuda.dll").exists()
    ):
        if (exe.parent / "lmstudiocore.dll").exists() and not (exe.parent / "cudart64_13.dll").exists():
            for name in CUDA12:
                if not (exe.parent / name).is_file():
                    raise FileNotFoundError(f"{name} missing from private CUDA 12 runtime")
    p = subprocess.run(
        [str(exe), "--version"],
        cwd=exe.parent,
        capture_output=True,
        timeout=45,
        creationflags=quiet_windows(),
    )
    if p.returncode:
        raise RuntimeError(f"llama-server --version failed with 0x{p.returncode & 0xFFFFFFFF:08x}")
    return (p.stdout + p.stderr).decode("utf-8", "replace").strip()[:512]


def stage(engine: Path, vendor: Path):
    dest = HOME / "llama"
    dest.mkdir(exist_ok=True, parents=True)
    files = [engine / "llama-server.exe", *engine.glob("*.dll"), *(vendor / f for f in CUDA12)]
    for src in files:
        if not src.is_file():
            raise FileNotFoundError(str(src))
        target = dest / src.name
        if target.exists() and not filecmp.cmp(src, target, shallow=False):
            raise FileExistsError(
                f"Different runtime already in {dest}, please choose a new RCA_RUN_DIR"
            )
    for src in files:
        target = dest / src.name
        if not target.exists():
            shutil.copy2(src, target)
    return dest / "llama-server.exe"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--engine", type=Path, default=ENGINE, help="local LM Studio backend directory")
    cli.add_argument(
        "--vendor", type=Path, default=VENDOR, help="matching LM Studio CUDA 12 vendor DLL folder"
    )
    cli.add_argument("--check", action="store_true", help="verify RCA_LLAMA instead of staging")
    args = cli.parse_args()
    exe = LLAMA if args.check else stage(args.engine, args.vendor)
    print(exe, validate_executable(exe), sep="\n")


if __name__ == "__main__":
    main()
