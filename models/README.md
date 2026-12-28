# 参赛配置与本地文件核对

10 款本地模型。点击模型名可打开实测权重或关联来源。这里记录选定的文件，实际成绩和测得的显存以[结果页](../results/README.md)为准。首发只使用单路，推理设备为单张 RTX PRO 6000 Blackwell Workstation Edition。

| 代号 | 组别 | 模型 | 量化 | 引擎 | MTP | 思考档 | 主文件 SHA-256 前 12 位 |
|---|---|---|---|---|---|---|---|
| [jc][model-jc] | 16GB+ | [JonathanColetti · Qwen3.8-27B Uncensored][model-jc] | Q5_K_M | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 24780644a95f |
| [q9][model-q9] | 8GB | [Qwen3.5-9B][model-q9] | Q4_K_M | llama.cpp 63cce87 | 关 | off / on | 03b74727a860 |
| [devin][model-devin] | 8GB | [Qwen4-35B-A3B · Devin][model-devin] | Q5_K_M + Q8 PLE | Strata 0.1.84 | 开 | off / low / high / xhigh | 6dba32314f11 |
| [stock][model-stock] | 8GB | [Qwen4-35B-A3B · Official][model-stock] | Q5_K_M + Q8 PLE | Strata 0.1.84 | 开 | off / low / high / xhigh | 636fc4cdf791 |
| [iq3][model-iq3] | 16GB | [Qwen3.8-27B · Unsloth][model-iq3] | UD-IQ3_XXS | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 0a6129dcbbbe |
| [sc117][model-sc117] | 16GB+ | [SC117 · Qwen3.8 Flash Next GSQ-RCO Abliterated][model-sc117] | IQ3_S | Strata 0.1.73 | 开 | off / low / medium / xhigh | 40f369eca301 |
| [muse][model-muse] | 16GB+ | [Muse-Glimmer-1.5-30B][model-muse] | Q5_K_M | llama.cpp 63cce87 | 关 | low / medium / high / xhigh | 6924285f8071 |
| [museu][model-museu] | 16GB+ | [Muse-Glimmer-1.5-30B OpenUncensored][model-museu] | Q5_K_M | llama.cpp 63cce87 | 关 | low / medium / high / xhigh | 315159d4e259 |
| [chimera][model-chimera] | 16GB+ | [Chimera v1.1 · Shrike][model-chimera] | NVFP4 | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | a0c275b6656b |
| [scarlet][model-scarlet] | 16GB+ | [ScarletKc 2.0][model-scarlet] | Q5_K_M | llama.cpp 63cce87 | 开 | off / low / medium / xhigh | 85cd8f551138 |

## 本地转换版本

- [Qwen4 官方版][model-stock]链接指向转换前的官方权重，[Devin 版][model-devin]指向发布者提供的关联仓库。复测还需配套的 Strata 主干、专家包、PLE 和视觉投影，详见[启动说明](../REPRODUCE.md)。
- [Muse-Glimmer OpenUncensored][model-museu]链接指向上游模型。实测的 Q5_K_M 由本地量化得到，视觉投影与[原版][model-muse]相同。

## 推荐配置的视觉投影

纯视觉复测需要同时准备模型权重和视觉投影（mmproj）。下表中的量化文件和视觉投影链接均已按[实测文件指纹](artifacts.json)核对。[OpenUncensored 版][model-museu]只提供上游来源和配套视觉投影。[Unsloth Qwen3.8-27B UD-IQ3_XXS][model-iq3] 后来更新过同名文件，复测请使用表中的历史版本。[SC117][model-sc117] 的 IQ3_S 目录中两个分片都要下载。

| 模型权重 | 配套视觉投影 |
|---|---|
| [Qwen3.5-9B Q4_K_M][model-q9] | [mmproj-F16.gguf](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/blob/3885219b6810b007914f3a7950a8d1b469d598a5/mmproj-F16.gguf) |
| [Unsloth Qwen3.8-27B UD-IQ3_XXS][model-iq3] | [mmproj-BF16.gguf](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/blob/f1bfb127c64f7072bdd2cad55f258b9c8b2910fe/mmproj-BF16.gguf) |
| [ScarletKc 2.0 Q5_K_M][model-scarlet] | [mmproj-ScarletKc_ScarletKc-2.0-bf16.gguf](https://huggingface.co/bartowski/ScarletKc_ScarletKc-2.0-GGUF/blob/8f9ec5d386e7a3d434c2b36cea309fcc1828bc1f/mmproj-ScarletKc_ScarletKc-2.0-bf16.gguf) |
| [SC117 Flash Next IQ3_S][model-sc117] | [mmproj-Qwen3.8-Flash-Next-BF16.gguf](https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF/blob/ce215a14b122365549de2d69c5ea480ff32233d6/mmproj-Qwen3.8-Flash-Next-BF16.gguf) |
| [JonathanColetti Qwen3.8-27B Q5_K_M][model-jc] | [mmproj-Qwen3.8-27B-Uncensored-F16.gguf](https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF/blob/45d0fc0ad6cfcf9eeee6008ddaea925536409b18/mmproj-Qwen3.8-27B-Uncensored-F16.gguf) |
| [Chimera v1.1 NVFP4][model-chimera] | [Chimera-v1.1-mmproj-f16.gguf](https://huggingface.co/aichatdiy/Chimera-v1.1/blob/552f854a7be42cb53ac638624676758026609632/Chimera-v1.1-mmproj-f16.gguf) |
| [Muse-Glimmer 1.5 Q5_K_M][model-muse] / [OpenUncensored 版][model-museu] | [mmproj-Muse-Glimmer-1.5-30B-f16.gguf](https://huggingface.co/bartowski/Muse-Glimmer-1.5-30B-GGUF/blob/3c3ccdaf7ac7a143554f67852ad2979e7ceb3733/mmproj-Muse-Glimmer-1.5-30B-f16.gguf) |

## 如何匹配自己的模型

[完整指纹表](artifacts.json) 包含模型主权重、视觉投影、指定的专家包、MTP 和运行时文件，保留文件名、字节数和 SHA-256。不同量化、重打包、修改模板、移除 MTP 都可能产生相同名称但不同内容。完整指纹匹配时再对照本机设置。

1. 在 [roster.py](../rca/roster.py) 找到实际文件及对应代号。自有目录的配置方法见[复测说明](../REPRODUCE.md)。
2. 运行 <code>python -m rca.fingerprints jc</code>，默认输出到运行目录下的 <code>artifacts.json</code>。替换最后的代号可以校验对应选手。
3. 核对每项角色和散列，特别留意视觉投影。Strata 使用转换后的本地组合文件，需同时核对配套主干、专家包与 PLE 表。[SC117][model-sc117] 的两份 GGUF 共同参与推理。

## 在线与特邀

点击模型名查看对应版本的官方说明。

| 接口或宿主 | 选手 | 有效思考档 |
|---|---|---|
| DeepSeek API | [DeepSeek V4.1 Flash 1214][model-flash] | off / low / high / max |
| Codex | [GPT-6.3 Astra][model-gpt-6.3-astra] | low / medium / high / xhigh / max / persistent |
| Codex | [GPT-6.2 Sol][model-gpt-6.2-sol] | low / medium / high / xhigh / max |
| Codex | [GPT-6.1 Terra][model-gpt-6.1-terra] | low / medium / high / xhigh / max |
| Codex | [GPT-6 Luna][model-gpt-6-luna] | low / medium / high / xhigh / max |

不同宿主的控制方式与计时差异详见[测量方法](../METHODOLOGY.md)。所有选手使用相同的 24 道题与原始截图。

[model-jc]: https://huggingface.co/JonathanColetti/Qwen3.8-27B-Uncensored-GGUF/blob/45d0fc0ad6cfcf9eeee6008ddaea925536409b18/Qwen3.8-27B-Uncensored-Q5_K_M.gguf
[model-q9]: https://huggingface.co/unsloth/Qwen3.5-9B-GGUF/blob/3885219b6810b007914f3a7950a8d1b469d598a5/Qwen3.5-9B-Q4_K_M.gguf
[model-devin]: https://huggingface.co/aichatdiy/Qwen4-35B-A3B-uncensored-HQ-engram-GGUF
[model-stock]: https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8
[model-iq3]: https://huggingface.co/unsloth/Qwen3.8-27B-GGUF/blob/f1bfb127c64f7072bdd2cad55f258b9c8b2910fe/Qwen3.8-27B-UD-IQ3_XXS.gguf
[model-sc117]: https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF/tree/ce215a14b122365549de2d69c5ea480ff32233d6/IQ3_S
[model-muse]: https://huggingface.co/bartowski/Muse-Glimmer-1.5-30B-GGUF/blob/3c3ccdaf7ac7a143554f67852ad2979e7ceb3733/Muse-Glimmer-1.5-30B-Q5_K_M.gguf
[model-museu]: https://huggingface.co/OpenUncensored/Muse-Glimmer-1.5-30B-Uncensored
[model-chimera]: https://huggingface.co/aichatdiy/Chimera-v1.1/blob/552f854a7be42cb53ac638624676758026609632/Chimera-v1.1-NVFP4.gguf
[model-scarlet]: https://huggingface.co/bartowski/ScarletKc_ScarletKc-2.0-GGUF/blob/8f9ec5d386e7a3d434c2b36cea309fcc1828bc1f/ScarletKc_ScarletKc-2.0-Q5_K_M.gguf
[model-flash]: https://api-docs.deepseek.com/zh-cn/news/news261214/
[model-gpt-6.3-astra]: https://developers.openai.com/api/docs/models/gpt-6.3-astra
[model-gpt-6.2-sol]: https://developers.openai.com/api/docs/models/gpt-6.2-sol
[model-gpt-6.1-terra]: https://developers.openai.com/api/docs/models/gpt-6.1-terra
[model-gpt-6-luna]: https://developers.openai.com/api/docs/models/gpt-6-luna
