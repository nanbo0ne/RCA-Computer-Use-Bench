# 在本机复测 R.C.A. Computer-Use Bench 1.0

## 先跑不需要模型的部分

首发环境是 Windows 11（26200）、Python 3.13.15、Edge 159.0.4402.78 和 Playwright 1.65.3。安装依赖后可以直接做题和检查评分。以下命令在仓库根目录的 PowerShell 运行。无需连接真人账号或打开目标站点。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m tests.referee
.\.venv\Scripts\python.exe -m rca.panel
```

打开 [本机面板](http://127.0.0.1:17870/) 或 [手动练习](http://127.0.0.1:17870/practice)。面板是独立进程，重载网页不影响考试。另开一个 PowerShell 窗口操作引擎。没有 Edge 时可安装 Playwright Chromium，并将环境变量 `RCA_BROWSER` 设为 `chromium`。不同浏览器、字体、系统和缩放条件可能让像素发生变化，成绩应另标环境。验收脚本用固定动作检查 24 个关卡，不写正式成绩。

## 用 DeepSeek Harness 跑本地模型

本次采用 DeepSeek Harness 0.3.0-rc.5 的 Windows 本地 CLI（`dsh.cmd`）。RCA 为每道题启动独立的 headless 会话，禁用终端、文件、网页和子代理等通用工具。模型看原始 PNG、题目、动作说明及至多 12 个最近动作。RCA 将返回的动作绑定到一次性的工具调用，DSH 调度 `rca_screen`，裁判在隔离的浏览器中执行并重新截图。运行时不会把页面 DOM、目标框、坐标提示、判题状态、真实桌面或答案传给参赛模型。

需要具备图像输入能力的模型和匹配的视觉投影。权重和引擎需要自行准备。仓库不分发模型、CUDA 动态库或应用程序。默认模型目录及相对路径见 [roster.py](rca/roster.py)，自有目录可通过环境变量指定。为复测不同版本，**每个版本使用不同的运行目录**。所有窗口都要使用相同的运行目录。默认是仓库下的 `.runs`。

| 环境变量 | 用途 |
|---|---|
| `RCA_RUN_DIR` | 状态、私有成绩、最新画面及日志，默认 `.runs` |
| `RCA_DSH` | 指向 DeepSeek Harness 自带的 `dsh.cmd`，默认从本机应用目录查找 |
| `RCA_MODELS` | GGUF 模型库根目录，按发布者和模型目录排列，每个目录仅匹配一个 mmproj |
| `RCA_LLAMA` | 已可独立启动且依赖齐全的 llama-server，默认使用运行目录下的 `llama/llama-server.exe` |
| `RCA_STRATA` | 已完成转换的 Strata 安装目录 |
| `RCA_PORT` / `RCA_ENGINE_PORT` | 本机面板默认 17870，特邀通道使用面板端口加一，推理端口默认 17874 |

### 验证工具与 CUDA 依赖

```powershell
.\.venv\Scripts\python.exe -m rca.dsh
.\.venv\Scripts\python.exe -m rca.prepare
.\.venv\Scripts\python.exe -m rca.prepare --check
.\.venv\Scripts\python.exe -m rca.launch q9 --check
```

首发使用 LM Studio Windows CUDA 12 后端 2.90.0 的 llama.cpp（63cce87）。`rca.prepare` 把该后端的 EXE、DLL 与同版本 vendor 中的 cudart、cuBLAS、cuBLASLt 放入独立目录，预检版本。可通过 `--engine` 和 `--vendor` 指定两个来源目录。不会改全局 PATH。若已有完整的独立 llama-server，可指定 `RCA_LLAMA` 并只执行 `--check`。不要从第三方 DLL 下载站补库。

### 运行和续跑

```powershell
# 单模型，所有实际支持的思考档，每档完整三遍
.\.venv\Scripts\python.exe -m rca.launch q9

# 串行队列，结束后卸载本次启动的进程
.\.venv\Scripts\python.exe -m rca.launch jc q9 devin stock iq3 sc117 muse museu chimera scarlet
```

启动器检查本地端口和配置。如果端口忙，不会去终止已有进程。外部已启动的同一模型也可通过 `python -m rca.run jc --pid <llama-server进程号>` 连接，模型别名、路径和视觉能力会先经过校验。运行器按模型、思考档、轮次和题号落盘，启动同一命令会跳过已完成记录。仅对基础设施中断重试，操作错误、超时和得分低都保留。若需要暂停，可在运行目录的 `control` 下创建空文件 `pause-local` 或 `pause-flash`，当前题完成后退出。续跑前移除对应标记。

- llama.cpp 使用单路、32,768 上下文、全层 GPU、Flash Attention。MTP 模型配置在名册标注，草稿上限为 2。视觉输入由同一模型的 mmproj 处理。
- Strata 读取既有离线 profile 并在运行目录另存本机配置。本机 [Qwen4 官方版][model-stock]和 [Devin 版][model-devin]使用 `Qwen4-Arena-1219/config/{devin,stock}.json`、配套专家包、PLE、视觉、MTP 和 0.1.84 引擎。[SC117][model-sc117] 使用 `strata-sc117-iq3_s.json`、配套分片与 0.1.73 引擎。单独的主干 GGUF 不够。自建模型库需要将 profile 及路径适配到本机，可先运行 `--check`。不要直接使用他人来源不明的可执行程序或配置。
- Strata 使用 `--expert-cache auto`。本机启动日志确认，[Qwen4 官方版][model-stock]和 [Devin 版][model-devin]均预装了全部 10,240 个专家，[SC117][model-sc117] 预装了全部 24,576 个专家。这里的驻留数只统计 GPU 专家缓存，引擎仍会使用内存、映射文件或在处理输入时临时借用缓存空间。[Qwen4 官方版][model-stock]和 [Devin 版][model-devin]使用 FP16 KV 和 MTP spec 2，[SC117][model-sc117] 使用 INT8 KV 和 MTP spec 4。PLE 表保持 direct 读取。三者的本次配置将视觉 token 上限设为 1,536。引擎读取的专家画像来自运行目录中的独立副本，原 profile 不改写。
- Windows 独占显存由 WDDM 的 GPU Process Memory 计数器采样，包含服务进程及子进程。整卡同时用 NVML 采样，缺少进程计数时另标整卡增量。采样周期约 250 ms，极短峰值可能未捕获。显卡推理设备为索引 0。

### 排查 Strata 速度

1. 查看运行目录下的 `engines/<模型代号>/engine.log`。先搜索 `expert cache` 和 `pre-filled`，核对实际驻留显存的专家数。GPU 利用率很高时，仍可能有不少专家交给 CPU 或从文件调入。
2. 默认自动分配。可用另一个终端和单独的运行目录复测，也可将下方的 `auto` 改为实际要测试的专家槽数。先确认前一次服务已经退出。模型和精度保持相同，`auto` 会根据当时可用显存重新决定驻留数量。请勿把两种驻留方案的记录拼成一个思考档。
3. 比较相同输入下的**动作、耗时和显存**。CPU 与 GPU 的浮点舍入可能不同。换了专家分配后，哪怕是温度 0，也不能保证与上次逐字相同。完整复测时应使用统一的启动配置。

```powershell
$env:RCA_RUN_DIR = Join-Path $PWD '.runs/compare-auto'
.\.venv\Scripts\python.exe -m rca.launch stock --slots auto --check
.\.venv\Scripts\python.exe -m rca.launch stock --slots auto
```

## 云端与特邀模型

`python -m rca.run flash` 读取进程环境中的 `DEEPSEEK_API_KEY`。请用自己的密钥，注意调用会计费。只通过官方接口发送合成题面与本题的动作历史。不要把密钥放在仓库、命令参数、截图或公开日志中。[DeepSeek Flash][model-flash] 采用服务商的 `deepseek-flash` 别名，服务更新后请记录实际版本及运行日期。

Codex 特邀组需要能指定相应模型和思考档的子代理。先启动 `python -m rca.guest`。每次给新选手分配一个空闲槽位（g1、g2、g3 之一）、一个思考档和一个轮次。例如使用 `python step.py g1 gpt-6.2-sol_low 1 '[]'` 获取当前题目和截图文件路径，再用相同参数把最后一项换成动作 JSON。只允许读取当前任务的题面、截图与本人的操作历史。每题自动重置，完成 24 题返回 `finished`。特邀模型的上下文管理和推理预算由宿主控制。该组独立展示，不能用普通本地 CLI 直接复刻其推理后端。

## 可复现的边界

目标是相同的题面、环境、动作和评分。推理引擎、GPU 调度、采样、云端别名及宿主上下文均可能影响输出。相同模型重跑有机会得到不同分数。以原始三轮成绩和行为记录为准。面板中的估时会随着任务难度和思考档变化，未开跑的项目参考同一通道的实测耗时。本地估时会区分引擎、是否开启思考、思考档、题目类别和题号。暂时没有本档数据时，面板也会参考推理引擎、MTP 开关和可用思考档列表都相同的其他配置。某档第一次做完一道题后，优先使用这次实测估计后两次。换引擎和首轮样本不足时误差可能较大。估时与得分无关。运行目录中含原始速度和本机路径，请保留在本地。

## 导出与核验

```powershell
# 不需要接入推理服务的规则检查
.\.venv\Scripts\python.exe -m unittest discover -s tests

# 对照固定版本检查单题记录、首屏、三轮编号、速度计算与显存采样
.\.venv\Scripts\python.exe -m rca.audit

# 只导出已经跑完三轮的选手。默认保存在运行目录里的 public
.\.venv\Scripts\python.exe -m rca.report --partial

# 全部选手参加时，强制缺数失败
.\.venv\Scripts\python.exe -m rca.audit --strict
.\.venv\Scripts\python.exe -m rca.report --out results

# 用隔离的浏览器执行公开动作，不调用模型或联网服务
.\.venv\Scripts\python.exe -m rca.replay results/traces.json
```

面板的 [阶段成绩册](http://127.0.0.1:17870/report) 自动收录已完成三轮的档位。页面打开后可按需刷新，导出的 `index.html` 可单独保存并离线打开。发布前要检查 `traces.json` 中由模型键入的文本。若字体或浏览器不同导致首帧不一致，可以加 `--ignore-image-hash` 仅复核行为，需在报告中标注跳过了图像核对。

复核会按题面指纹、浏览器版本、首帧及动作序列去重，对应多个题次的相同轨迹只需实际执行一次，每条记录都要与重放结果比对。默认每次重新执行，可用 `--cache` 复用本机此前做过的校验。单独核对一档可用 `--seat jc_off`。结论与异常记录写到私有运行目录中的 `replay-check.json`。

## 计分数据格式

- `summary.json` 汇总版本、题面、类别权重、全三轮得分和风险。榜单只接纳每档有 72 条完整记录的选手。若基准模型四档尚未全部完成，相对速度先留空。
- `trials.csv` 每行一次操作任务，含题号、轮次、得分、成功状态、停止原因、步数、错误计数、耗时、显存、速度百分比、引擎和首帧指纹。
- `traces.json` 除单题结果外还保留实际执行的动作与四项分数。仅记录可观察的输入，未保存内部思维文本。
- `local.svg`、`guest.svg` 和 `tasks.svg` 为 GitHub 自带的静态榜单与热力图。离线网页从导出的汇总数据生成，无第三方脚本或网络依赖。

## 复核别人发布的成绩

无需密钥或本地模型。下载完整仓库并在根目录执行。第一条命令只使用 Python 标准库，可在没有安装其他依赖的机器上运行。它检查 PNG 首帧、每个档位三轮数据是否齐全、分项加总、逐题热力图、CSV 和交互页是否一致。第二条使用上面安装好的 Playwright 回放题目，遇到原生滚动时等待视口停稳。第三条检查横评页的筛选、任务推荐与并排回放。

```powershell
python -m rca.check_public results --questions questions
.\.venv\Scripts\python.exe -m rca.replay results/traces.json
.\.venv\Scripts\python.exe -m tests.output_ui
.\.venv\Scripts\python.exe -m tests.panel_ui
```

完整的[首发文件指纹](models/artifacts.json)可用于对照。若要检查模型是否是同一份量化与视觉组件，可运行 `python -m rca.fingerprints jc`。省略模型代号将顺序读取所有本地模型的主权重、指定配套组件与引擎，耗时取决于存储速度，只写出文件名、角色、字节数和 SHA-256，不复制模型。特邀组在 [GUEST.md](GUEST.md) 中给出了与预设接口配套的参赛说明，示例命令假定当前目录是仓库根目录。

## 逐步对照两份操作记录

下载仓库里的 [R06 回放](examples/R06.html)，用浏览器打开即可逐步对比同一模型在 low 和 xhigh 两个思考档中的表现。红圈标出下一步目标，操作后显示当前检查点和错误数。画面由题库与动作记录重建。显式展示同批次内的每一步，时间轴与模型原始思考耗时无关。另有 [M04 切换标签](examples/M04.html)、[M07 同模型不同轮次](examples/M07.html) 和 [R08 文件传递](examples/R08.html)。这四份回放都可以离线打开。

用本机的 Edge 和 Playwright 就能生成其他对照，无需模型、密钥或联网。按 [ranking.csv](results/ranking.csv) 的 `id` 选取一个或两个完整档位。下面第一条命令生成同一题第 1 轮的并排回放，第二条对照同一档在不同轮次的操作。默认输出到运行目录下的 `watch.html`，指定 `--out` 可换文件名。

```powershell
.\.venv\Scripts\python.exe -m rca.watch R06 jc_low jc_xhigh --out compare.html
.\.venv\Scripts\python.exe -m rca.watch M07 museu_low museu_low --round 1 --other-round 2 --out rounds.html
```

默认检查题目、首帧、完成状态与分数。如果字体或浏览器不同，可加 `--ignore-image-hash` 只跳过首帧像素检查。重建结果与记录的判分不一致时停止生成。通过 `--from-dir` 可改用自己导出的目录。

[model-devin]: https://huggingface.co/aichatdiy/Qwen4-35B-A3B-uncensored-HQ-engram-GGUF
[model-stock]: https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/c93e56b88723044caa5fb44d752795e41f7a0cc8
[model-sc117]: https://huggingface.co/SC117/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF/tree/ce215a14b122365549de2d69c5ea480ff32233d6/IQ3_S
[model-flash]: https://api-docs.deepseek.com/zh-cn/news/news261214/
