"""The declared field. A seat is a (model, effective effort) pair."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("RCA_RUN_DIR", ROOT / ".runs")).resolve()
MODEL_DIR = Path(os.environ.get("RCA_MODELS", "I:/LM models"))
STRATA = Path(os.environ.get("RCA_STRATA", "D:/Strata"))
LLAMA = Path(os.environ.get("RCA_LLAMA", HOME / "llama/llama-server.exe"))
DSH = Path(
    os.environ.get(
        "RCA_DSH",
        Path(os.environ.get("LOCALAPPDATA", "."))
        / "Programs/DeepSeek Harness/resources/runtime/cli/bin/dsh.cmd",
    )
)
PORT = int(os.environ.get("RCA_PORT", "17870"))
LLM_PORT = int(os.environ.get("RCA_ENGINE_PORT", "17874"))
TIDS = [f"{p}{i:02}" for p in "EMR" for i in range(1, 9)]
N_ROUNDS = 3
TOTAL = N_ROUNDS * len(TIDS)
Q38 = "off low medium xhigh"
Q4 = "off low high xhigh"
MUSE = "low medium high xhigh"
GPT = "low medium high xhigh max"
MODELS = {}


def model(key, name, tier, quant, effort, file="", engine="llama.cpp", mtp=False):
    MODELS[key] = dict(
        id=key,
        name=name,
        tier=tier,
        quant=quant,
        efforts=effort.split(),
        file=file,
        engine=engine,
        mtp=mtp,
    )


model(
    "jc",
    "JonathanColetti · Qwen3.8-27B Uncensored",
    "16GB+",
    "Q5_K_M",
    Q38,
    "JonathanColetti/Qwen3.8-27B-Uncensored-GGUF/Qwen3.8-27B-Uncensored-Q5_K_M.gguf",
    mtp=True,
)
model("q9", "Qwen3.5-9B", "8GB", "Q4_K_M", "off on", "unsloth/Qwen3.5-9B-GGUF/Qwen3.5-9B-Q4_K_M.gguf")
model("devin", "Qwen4-35B-A3B · Devin", "8GB", "Q5_K_M + Q8 PLE", Q4, "devin", "Strata", True)
model("stock", "Qwen4-35B-A3B · Official", "8GB", "Q5_K_M + Q8 PLE", Q4, "stock", "Strata", True)
model(
    "iq3",
    "Qwen3.8-27B · Unsloth",
    "16GB",
    "UD-IQ3_XXS",
    Q38,
    "unsloth/Qwen3.8-27B-GGUF/Qwen3.8-27B-UD-IQ3_XXS.gguf",
    mtp=True,
)
model(
    "sc117",
    "SC117 · Qwen3.8 Flash Next GSQ-RCO Abliterated",
    "16GB+",
    "IQ3_S",
    Q38,
    "sc117",
    "Strata",
    True,
)
model(
    "muse",
    "Muse-Glimmer-1.5-30B",
    "16GB+",
    "Q5_K_M",
    MUSE,
    "bartowski/Muse-Glimmer-1.5-30B-GGUF/Muse-Glimmer-1.5-30B-Q5_K_M.gguf",
)
model(
    "museu",
    "Muse-Glimmer-1.5-30B OpenUncensored",
    "16GB+",
    "Q5_K_M",
    MUSE,
    "Local/Muse-Glimmer-1.5-30B-OpenUncensored-GGUF/Muse-Glimmer-1.5-30B-OpenUncensored-Q5_K_M.gguf",
)
model(
    "chimera",
    "Chimera v1.1 · Shrike",
    "16GB+",
    "NVFP4",
    Q38,
    "Shrike/Chimera-v1.1/Chimera-v1.1-NVFP4.gguf",
    mtp=True,
)
model(
    "scarlet",
    "ScarletKc 2.0",
    "16GB+",
    "Q5_K_M",
    Q38,
    "bartowski/ScarletKc_ScarletKc-2.0-GGUF/ScarletKc_ScarletKc-2.0-Q5_K_M.gguf",
    mtp=True,
)
model(
    "flash",
    "DeepSeek V4.1 Flash 1214",
    "在线",
    "API",
    "off low high max",
    "deepseek-flash",
    "DeepSeek API",
)
for name in ("6.3 Astra", "6.2 Sol", "6.1 Terra", "6 Luna"):
    key = "gpt-" + name.lower().replace(" ", "-")
    model(
        key, "GPT-" + name, "特邀", "Codex", GPT + (" persistent" if "6.3" in name else ""), key, "Codex"
    )


def seats():
    return [f"{k}_{e}" for k, v in MODELS.items() for e in v["efforts"]]


def lane(key):
    return "guest" if key.startswith("gpt-") else "api" if key == "flash" else "gpu"


def files(key):
    f = MODEL_DIR / MODELS[key]["file"]
    proj = list(f.parent.glob("*mmproj*.gguf"))
    if not f.is_file() or len(proj) != 1:
        raise FileNotFoundError(f"check {f.name} / projector ({len(proj)})")
    return f, proj[0]


if __name__ == "__main__":
    print(len(seats()), "seats,", TOTAL * len(seats()), "trials")
    for k, m in MODELS.items():
        if m["engine"] == "llama.cpp":
            print(k, *[x.name for x in files(k)])
