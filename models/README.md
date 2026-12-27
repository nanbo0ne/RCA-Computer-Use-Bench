# 参赛配置与本地文件核对

10 款本地模型。这里记录选定的文件，实际成绩和测得的显存以[结果页](../results/README.md)为准。首发只使用单路，推理设备为单张 RTX PRO 6000 Blackwell Workstation Edition。

| 代号 | 组别 | 模型 | 量化 | 引擎 | MTP | 思考档 | 主文件 SHA-256 前 12 位 |
|---|---|---|---|---|---|---|---|
| jc | 16GB+ | JonathanColetti · Qwen3.8-27B Uncensored | Q5_K_M | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 24780644a95f |
| q9 | 8GB | Qwen3.5-9B | Q4_K_M | llama.cpp 63cce87 | 关 | off / on | 03b74727a860 |
| devin | 8GB | Qwen4-35B-A3B · Devin | Q5_K_M + Q8 PLE | Strata 0.1.84 | 开 | off / low / high / xhigh | 6dba32314f11 |
| stock | 8GB | Qwen4-35B-A3B · Official | Q5_K_M + Q8 PLE | Strata 0.1.84 | 开 | off / low / high / xhigh | 636fc4cdf791 |
| iq3 | 16GB | Qwen3.8-27B · Unsloth | UD-IQ3_XXS | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 0a6129dcbbbe |
| sc117 | 16GB+ | SC117 · Qwen3.8 Flash Next GSQ-RCO Abliterated | IQ3_S | Strata 0.1.73 | 开 | off / low / medium / xhigh | 40f369eca301 |
| muse | 16GB+ | Muse-Glimmer-1.5-30B | Q5_K_M | llama.cpp 63cce87 | 关 | low / medium / high / xhigh | 6924285f8071 |
| museu | 16GB+ | Muse-Glimmer-1.5-30B OpenUncensored | Q5_K_M | llama.cpp 63cce87 | 关 | low / medium / high / xhigh | 315159d4e259 |
| chimera | 16GB+ | Chimera v1.1 · Shrike | NVFP4 | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | a0c275b6656b |
| scarlet | 16GB+ | ScarletKc 2.0 | Q5_K_M | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 85cd8f551138 |

## 如何匹配自己的模型

[完整指纹表](artifacts.json) 包含模型主权重、视觉投影、指定的专家包、MTP 和运行时文件，保留文件名、字节数和 SHA-256。不同量化、重打包、修改模板、移除 MTP 都可能产生相同名称但不同内容。完整指纹匹配时再对照本机设置。

1. 在 [roster.py](../rca/roster.py) 找到实际文件及对应代号。自有目录的配置方法见[复测说明](../REPRODUCE.md)。
2. 运行 <code>python -m rca.fingerprints jc</code>，默认输出到运行目录下的 <code>artifacts.json</code>。替换最后的代号可以校验对应选手。
3. 核对每项角色和散列，特别留意视觉投影。Strata 使用转换后的本地组合文件，需同时核对配套主干、专家包与 PLE 表。SC117 的两份 GGUF 共同参与推理。

[Qwen4 Devin 关联 HF 页面](https://huggingface.co/aichatdiy/Qwen4-35B-A3B-uncensored-HQ-engram-GGUF) · [Chimera v1.1](https://huggingface.co/aichatdiy/Chimera-v1.1)

## 在线与特邀

| 接口或宿主 | 选手 | 有效思考档 |
|---|---|---|
| DeepSeek API | DeepSeek V4.1 Flash 1214 | off / low / high / max |
| Codex | GPT-6.3 Astra | low / medium / high / xhigh / max / persistent |
| Codex | GPT-6.2 Sol | low / medium / high / xhigh / max |
| Codex | GPT-6.1 Terra | low / medium / high / xhigh / max |
| Codex | GPT-6 Luna | low / medium / high / xhigh / max |

不同宿主的控制方式与计时差异详见[测量方法](../METHODOLOGY.md)。所有选手使用相同的 24 道题与原始截图。
