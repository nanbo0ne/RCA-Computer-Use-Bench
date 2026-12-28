# R.C.A. Computer-Use Bench

**Reasoning & Computing Agent**　·　中文纯视觉电脑操作横评　·　v1.0

[按任务选本地模型](results/README.md#按任务选本地模型)　·　[所有思考档](results/README.md)　·　[下载交互成绩册](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/results/index.html)　·　[汇总 CSV](results/ranking.csv)　·　[动作记录](results/traces.json)

15 款模型，63 个独立思考档，每档在相同的 24 道公开题上跑 3 轮，共 **4,536 个题次**。模型看截图并发出鼠标键盘动作。题目在隔离的浏览器中模拟，判分取决于界面实际发生了什么。测试范围包括基础控件、动态交互和带广告干扰的拟真页面，不含高级任务。

## 先按可用显存筛选

**本地综合分最高的是 [SC117][model-sc117] xhigh，93.91 分，成功 69/72。** 如果留给模型的显存只有 16 GiB，可以先试 [Qwen3.8-27B 的 IQ3 版][model-iq3] xhigh。它与 [ScarletKc][model-scarlet] medium 三轮全过的 20 道题完全相同，两者都在 R05 连续三次下载了错误的附件。

| 组别 | 本地推荐配置 | 思考档 | 进程峰值 | 综合分 | 成功 | 严重误操作 | 相对解码速度 |
|---|---|---|---:|---:|---:|---:|---:|
| 8GB | [Qwen3.5-9B Q4_K_M][model-q9] | on | 7.70 GiB | **74.77** | 57/72 | 6 | 168.2% |
| 16GB | [Unsloth Qwen3.8-27B UD-IQ3_XXS][model-iq3] | xhigh | 15.04 GiB | **82.27** | 60/72 | 3 | 130.5% |
| 16GB+ | [ScarletKc 2.0 Q5_K_M][model-scarlet] | medium | 23.00 GiB | **83.35** | 60/72 | 3 | 95.5% |
| 16GB+ | [SC117 Flash Next IQ3_S][model-sc117] | xhigh | 55.50 GiB | **93.91** | 69/72 | 0 | 239.0% |

点击表中模型名可在 Hugging Face 查看本次实测的量化文件。[SC117][model-sc117] 需要目录中的两个分片。复测时请同时下载[配套的视觉投影文件](models/README.md#推荐配置的视觉投影)。

16GB+ 组列出两款选择。在进程显存峰值不超过 24 GiB 的所有配置中，[ScarletKc][model-scarlet] 的综合分最高。如果能为模型腾出约 56 GiB，可以试 [SC117][model-sc117]。

本地成绩均来自**单张 NVIDIA RTX PRO 6000 Blackwell Workstation Edition**。可用显存需要先扣除 Windows 桌面和其他软件的占用。例如 [9B][model-q9] 的实测峰值为 7.70 GiB，标称 8GB 的显卡未必有这么多空闲显存。

下图每款模型只列出综合分最高的思考档。带星号的 [Qwen4 官方版][model-stock] 和 [Devin 版][model-devin] 归在 8GB 组，本次开启全量 GPU 专家缓存后实测接近 28 GiB，选卡时以峰值为准。速度以 [JonathanColetti Qwen3.8-27B Uncensored Q5_K_M][model-jc] 开启 MTP 的四档合并均速为 100%，只在本机进度面板显示具体 TPS。

**本地各模型最高分档**　·　[完整条形图](results/local.svg)

| 模型 · 思考档 | 综合分 / 100 | 成功 | 三轮全过 | 严重误操作 | 相对速度 |
|---|---|---:|---:|---:|---:|
| [SC117 · Flash Next][model-sc117] · xhigh<br>16GB+ · IQ3_S · Strata · 55.50 GiB | **93.91**<br>![得分条](results/rows/sc117-score.svg)<br>中位 4.9 秒 | 69/72 | 23/24 | 0 | 239.0% |
| [ScarletKc 2.0][model-scarlet] · medium<br>16GB+ · Q5_K_M · llama.cpp · 23.00 GiB | **83.35**<br>![得分条](results/rows/scarlet-score.svg)<br>中位 8.1 秒 | 60/72 | 20/24 | 3 | 95.5% |
| [Chimera v1.1][model-chimera] · medium<br>16GB+ · NVFP4 · llama.cpp · 20.34 GiB | **82.52**<br>![得分条](results/rows/chimera-score.svg)<br>中位 6.3 秒 | 60/72 | 20/24 | 3 | 98.2% |
| [Qwen3.8 27B · J][model-jc] · xhigh<br>16GB+ · Q5_K_M · llama.cpp · 21.68 GiB | **82.39**<br>![得分条](results/rows/jc-score.svg)<br>中位 6.7 秒 | 60/72 | 20/24 | 3 | 99.6% |
| [Qwen3.8 27B · IQ3][model-iq3] · xhigh<br>16GB · UD-IQ3_XXS · llama.cpp · 15.04 GiB | **82.27**<br>![得分条](results/rows/iq3-score.svg)<br>中位 6.6 秒 | 60/72 | 20/24 | 3 | 130.5% |
| [Qwen3.5 9B][model-q9] · on<br>8GB · Q4_K_M · llama.cpp · 7.70 GiB | **74.77**<br>![得分条](results/rows/q9-score.svg)<br>中位 6.4 秒 | 57/72 | 19/24 | 6 | 168.2% |
| [Muse-Glimmer 1.5][model-muse] · low<br>16GB+ · Q5_K_M · llama.cpp · 23.09 GiB | **71.88**<br>![得分条](results/rows/muse-score.svg)<br>中位 10.7 秒 | 54/72 | 18/24 | 0 | 50.5% |
| [Muse · OpenUncensored][model-museu] · high<br>16GB+ · Q5_K_M · llama.cpp · 22.82 GiB | **68.48**<br>![得分条](results/rows/museu-score.svg)<br>中位 17.5 秒 | 51/72 | 17/24 | 6 | 54.9% |
| [Qwen4 · Official][model-stock] · xhigh<br>8GB＊ · Q5_K_M + Q8 PLE · Strata · 28.01 GiB | **60.06**<br>![得分条](results/rows/stock-score.svg)<br>中位 15.7 秒 | 45/72 | 15/24 | 0 | 333.1% |
| [Qwen4 · Devin][model-devin] · xhigh<br>8GB＊ · Q5_K_M + Q8 PLE · Strata · 27.97 GiB | **57.59**<br>![得分条](results/rows/devin-score.svg)<br>中位 13.0 秒 | 42/72 | 14/24 | 6 | 324.1% |

## 三道容易出错的任务

- **R05 论坛找附件**要求找到楼主最后一次更新的正式补丁。38 个本地档位里只有 7 个三轮全过，114 个题次中有 69 次触发严重误操作。实际用来下载文件时，建议由人核对发布者和版本。
- **R08 模拟文件传递**需要下载、解压并上传指定表格。只有 4 个本地档位三轮全过。点击[按任务选本地模型](results/README.md#按任务选本地模型)，能查到各题稳定完成者中显存峰值最低和用时最短的方案。
- **M04 切换标签**需要把收件箱里的取件码带回取件台。没有本地档位三轮全过。当前截图和操作历史不一定包含上一页的信息，比较模型时还要考虑宿主怎样保留上下文。

**每款模型最高分档的逐题表现**　·　[完整热力图](results/tasks.svg)

每组从左到右依次为第 1 至 8 题。每格数字为三轮中的成功次数。

| 模型 · 最高分档 | 三轮成功次数　·　初级 E01–08　 /　动态 M01–08　 /　拟真 R01–08 |
|---|---|
| [SC117 · Flash Next][model-sc117] · xhigh | ![E 33333333 / M 33303333 / R 33333333](results/rows/sc117-tasks.svg) |
| [ScarletKc 2.0][model-scarlet] · medium | ![E 30333333 / M 33303333 / R 33330330](results/rows/scarlet-tasks.svg) |
| [Chimera v1.1][model-chimera] · medium | ![E 30333333 / M 33303333 / R 33330330](results/rows/chimera-tasks.svg) |
| [Qwen3.8 27B · J][model-jc] · xhigh | ![E 30333333 / M 33303333 / R 33330330](results/rows/jc-tasks.svg) |
| [Qwen3.8 27B · IQ3][model-iq3] · xhigh | ![E 30333333 / M 33303333 / R 33330330](results/rows/iq3-tasks.svg) |
| [Qwen3.5 9B][model-q9] · on | ![E 33333333 / M 33300333 / R 33000333](results/rows/q9-tasks.svg) |
| [Muse-Glimmer 1.5][model-muse] · low | ![E 33333333 / M 33303303 / R 00333030](results/rows/muse-tasks.svg) |
| [Muse · OpenUncensored][model-museu] · high | ![E 33333333 / M 33300333 / R 03030030](results/rows/museu-tasks.svg) |
| [Qwen4 · Official][model-stock] · xhigh | ![E 33033333 / M 33303303 / R 03030000](results/rows/stock-tasks.svg) |
| [Qwen4 · Devin][model-devin] · xhigh | ![E 33303000 / M 33303033 / R 33000330](results/rows/devin-tasks.svg) |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · max | ![E 33333333 / M 33333333 / R 33333333](results/rows/gpt-6.2-sol-tasks.svg) |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · high | ![E 33333333 / M 33333333 / R 33333333](results/rows/gpt-6.3-astra-tasks.svg) |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · max | ![E 33333333 / M 33333333 / R 33333333](results/rows/gpt-6.1-terra-tasks.svg) |
| [GPT-6 Luna][model-gpt-6-luna] · xhigh | ![E 33333333 / M 33333333 / R 33330333](results/rows/gpt-6-luna-tasks.svg) |
| [DeepSeek V4.1 Flash][model-flash] · low | ![E 13133031 / M 21303321 / R 02221030](results/rows/flash-tasks.svg) |

将成绩册保存为 HTML 后直接在浏览器打开。展开「按具体任务和可用显存选本地模型」，选择需要的操作，再填写扣除系统和其他应用后留给模型的显存。每张卡上都有这项任务的三轮成功次数、严重误操作次数和用时中位数。没有一次成功的配置不会被推荐。综合榜还能按组别、量化、思考档和稳定性筛选。

展开「对照两个档位」，可把任意两档的 24 道题放在一起看。默认对照 [Qwen3.5-9B][model-q9] 的 off 和 on。开启思考后有 15 道题从三轮均失败变为三轮全过，其余 9 道题的成功次数不变。切换到「任一方出现严重误操作」可查出哪些操作仍需要人工确认。

## 测试条件和复测入口

- [24 道题及原始截图](questions/README.md)　·　[推理引擎、量化和文件指纹](models/README.md)　·　[评分口径](METHODOLOGY.md)　·　[复测与进度面板](REPRODUCE.md)
- 初级控件、动态交互、拟真页面分别占 25%、35%、40%。每轮按三类题目加权，三轮取平均。每个思考档单列，表中保留所有失败。解码速度和显存不计分。
- 每题重置。相同题目的首帧、目标、障碍触发规则和步数限制对所有选手一致。没有提供 DOM、OCR、坐标提示或真实桌面访问权限。三轮重复用于观察同一题的稳定性，不能据此推断所有网站或桌面应用的表现。
- 本地和 [DeepSeek Flash][model-flash] 通过 DeepSeek Harness 调用受限视觉工具，[GPT][gpt-catalog] 特邀由 Codex 子代理经截图桥操作。两条执行路径的上下文和推理预算有差异，详见[执行路径](METHODOLOGY.md#执行路径)。

## 本地模型逐项对照

### 基准模型的操作风险

[JonathanColetti Qwen3.8-27B Q5_K_M][model-jc] 共测试 288 次。xhigh 得 82.39 分，low 得 81.80 分，两档都完成 60/72，三轮稳定通过相同的 20 题。xhigh 的严重误操作从 low 的 6 次减到 3 次。下面两道题能看出具体差异。

- 在 R08 模拟文件传递中，low 三次都错传文件，xhigh 三次都耗尽步数。两档都不适合直接放手交付文件。
- 在 R06 软件设置中，low 三轮都用 6 步，xhigh 三轮都用 59 步。两档的解码速度仅相差 3.2 个百分点，实际等待却会因反复点击而拉长。
- [下载 R06 两档并排回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/R06.html)。在本机打开 HTML，拖动进度条可观察每一步操作。也可以[自己生成任意两档的回放](REPRODUCE.md#逐步对照两份操作记录)。

### [Qwen3.5-9B][model-q9] 要不要打开思考

**使用 [Qwen3.5-9B Q4_K_M][model-q9] 时建议打开思考。** 两档的进程峰值均为 7.70 GiB，8GB 显卡还需给桌面和其他软件留空间。开启思考后，出现无效动作的题次由 63 降到 27。其中，所有计步动作都无效的情况由 24 次降到 0 次。输出格式、坐标或动作参数不符合接口都会产生无效动作。

| 思考档 | 得分 | 成功 | 三轮全过 | 严重误操作 | 解码速度 | 单题中位耗时 | 单题 P90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| on | **74.77** | 57/72 | 19/24 | 6 | 168.2% | 6.4 秒 | 64.2 秒 |
| off | 18.05 | 12/72 | 4/24 | 6 | 165.2% | 4.7 秒 | 14.7 秒 |

换显卡后，可用自己实测的基准均速乘以表中的百分比，粗估另一个配置的解码速度。相对速度可能随显卡、推理引擎、系统内存和卸载策略变化，尤其是使用 Strata 时。

完成任务的时间还取决于生成量和操作次数。耗时包含失败尝试，早早停滞也可能缩短用时。两档在 R04 购物车与 R05 论坛附件中均三轮触发严重误操作，建议保留人工确认。[9B][model-q9] 的 on 档在 R08 文件传递中连续三次用 13 步完成，超过了同题未成功的 [27B 基准模型][model-jc]。[下载 R08 并排回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/R08.html)。

### [SC117][model-sc117] 的思考档怎么选

**看重覆盖面，优先试 xhigh。** [SC117][model-sc117] 使用 [Qwen3.8 Flash Next GSQ-RCO Abliterated][model-sc117] 的 IQ3_S 版本和 Strata 0.1.73。启用全量 GPU 专家缓存后，推理进程实测峰值 55.50 GiB，归在 16GB+ 组。

| 思考档 | 综合分 | 成功 | 三轮全过 | 严重误操作 | 解码速度 | 单题中位耗时 |
|---|---:|---:|---:|---:|---:|---:|
| xhigh | **93.91** | 69/72 | 23/24 | 0 | 239.0% | 4.9 秒 |
| medium | 91.35 | 66/72 | 22/24 | 0 | 238.6% | 4.2 秒 |
| low | 86.49 | 63/72 | 21/24 | 3 | 241.6% | 4.6 秒 |
| off | 70.29 | 51/72 | 17/24 | 3 | 223.3% | 4.0 秒 |

- R06 软件设置是 xhigh 多通过的那一题。它每轮用 57 步完成，medium 每轮耗尽 60 步。
- **若操作主要是文件传递，值得先试 medium。** 在 R08 上，medium 三轮各用 8 步，中位耗时 9.6 秒。xhigh 各用 29 步，中位耗时 52.3 秒。low 三轮都触发了严重误操作。
- [下载 M04 切换标签的并排回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/M04.html)。[SC117][model-sc117] xhigh 和 [GPT-6.2 Sol][model-gpt-6.2-sol] max 都打开了收件箱，也都返回了取件台。接下来前者反复切换，后者输入取件码并核销。**这一题会受到宿主记忆方式影响。** 本地与 [Flash][model-flash] 的下一次请求只带当前截图和最近动作，[GPT][gpt-catalog] 子代理可保留上一帧的对话上下文。详见[评测口径](METHODOLOGY.md#执行路径)。

### [Qwen4 官方版][model-stock]和 [Devin 版][model-devin]怎么选

两版最高综合分都出现在 xhigh，具体擅长的操作不同。下表只比较 xhigh，另六档见[逐档成绩表](results/README.md)。

| 版本 | 综合分 | 成功 | 基础得分 | 动态得分 | 情境得分 | 严重误操作 | 解码速度 | 进程显存峰值 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [官方版][model-stock] | **60.06** | 45/72 | 83.67 | 75.50 | 31.80 | 0 | 333.1% | 28.01 GiB |
| [Devin][model-devin] | 57.59 | 42/72 | 49.71 | 69.75 | 51.87 | 6 | 324.1% | 27.97 GiB |

- **基础控件和动态交互优先试[官方版][model-stock] xhigh。** 两类分别有 7 题和 6 题三轮全过。到了拟真页面，只有 R02 云盘和 R04 购物车三轮全过，其余 6 题因画面停滞而结束。[官方版][model-stock] high 在情境题上有 5 题三轮全过，但 R05 论坛附件三次均触发严重误操作。
- **软件下载、软件设置和资讯核实可以试 [Devin][model-devin] xhigh。** [官方版][model-stock] xhigh 在这三题上都停滞了，[Devin][model-devin] xhigh 三轮均成功。不过它在 R04 购物车和 R05 论坛附件三轮都触发了严重误操作。建议遇到付费、下载或提交时保留人工确认。

两版使用本地 Q5_K_M 权重、Q8 PLE 和 Strata 0.1.84。[官方版][model-stock]链接指向上游原始权重，[Devin][model-devin] 的链接指向作者提供的关联权重页。[文件指纹](models/README.md)用于核对实际测试版本。按约定把两版归在 8GB 组，**本次测速所用的显存约为 28 GiB，8GB 显卡无法照搬这套配置**。

早先的小缓存试跑使用 CPU 与 GPU 混合计算。改为全部专家驻留显存后，浮点舍入可能影响具体操作。两个版本的 8 个思考档已全部从第一题重新测试，旧记录不计入当前榜单。

### [Qwen3.8-27B IQ3][model-iq3] 和 [Q5][model-jc] 怎么选

**两款模型的 xhigh 表现很接近。** [Unsloth UD-IQ3_XXS][model-iq3] 得 82.27 分，[JonathanColetti Q5_K_M][model-jc] 得 82.39 分。两者都通过 60/72，失败的都是 E02 参会登记、M04 切换标签、R05 论坛附件和 R08 文件传递。[IQ3][model-iq3] 进程峰值 15.04 GiB，少用约 6.64 GiB，相对速度为 130.5%，[基准 Q5][model-jc] 的 xhigh 为 99.6%。两款同时存在权重来源和量化差异，无法把全部差异归因于量化位数。

### [Chimera][model-chimera] 通过的题目有何不同

[Chimera v1.1 NVFP4][model-chimera] 的进程峰值为 20.34 GiB。**常规操作建议从 medium 开始。** 它与 xhigh 都完成了 60/72 个题次。medium 得 82.52 分，严重误操作 3 次，xhigh 得 80.77 分，严重误操作 6 次。

- 在 R04 购物车中，medium 三轮全部完成，xhigh 三轮都触发严重误操作。在 R08 文件传递中，xhigh 三轮都完成了，medium 每轮在 59 步后主动结束，没有交付文件。
- R06 软件设置两档都成功，medium 每轮用 7 步，xhigh 每轮用 54 步。两者的相对解码速度只差 2.6 个百分点。对需要反复执行的任务，建议单独查看操作次数和实测耗时。

### [ScarletKc][model-scarlet] 的登记与视频任务

[ScarletKc 2.0 Q5_K_M][model-scarlet] 的进程峰值为 23.00 GiB。low、medium、xhigh 三档都完成 60/72 个题次，且都在 R05 论坛找附件里连续三次触发严重误操作。**优先处理登记表可以试 low，视频页面则先试 medium。**

- low 是三档里唯一三轮都通过 E02 参会登记的一档，但 R03 视频点播三轮都停滞了。
- medium 和 xhigh 三轮都通过了 R03，且三轮全过的 20 道题完全相同。两档综合分分别为 83.35 和 82.64。把档位降到 off 后只通过 42/72 个题次。

### [Muse-Glimmer 原版][model-muse]和 [OpenUncensored 版][model-museu]的思考强度

**[原版 Muse-Glimmer 1.5][model-muse] 建议从 low 开始。** 在相同的 1,536 token 单次输出上限下，它的成功次数最多，单题中位耗时也最短。high 在初级控件拿到满分，但在八道拟真题里只有 R03 视频点播三轮都成功。

| [原版][model-muse]思考档 | 综合分 | 成功 | 三轮全过 | 严重误操作 | 至少一次截断 | 单题中位耗时 |
|---|---:|---:|---:|---:|---:|---:|
| low | **71.88** | 54/72 | 18/24 | 0 | 0/72 | 10.7 秒 |
| medium | 66.55 | 50/72 | 16/24 | 3 | 0/72 | 17.3 秒 |
| high | 64.72 | 48/72 | 16/24 | 0 | 15/72 | 37.0 秒 |
| xhigh | 67.34 | 51/72 | 17/24 | 6 | 15/72 | 32.3 秒 |

如果经常需要在页面内嵌区域滚动，[原版][model-muse]只有 xhigh 三轮都完成了 M07 嵌套面板。同一档在 M05 动态表格和 R01 软件下载站均三次触发了严重误操作。

**[OpenUncensored 版][model-museu]**的进程峰值为 22.82 GiB，综合分最高的是 high 档。链接指向上游模型，实测使用本地量化的 Q5_K_M。它与[原版][model-muse]使用相同的视觉投影文件和推理引擎，主模型的文件指纹不同。

| [OpenUncensored][model-museu] 思考档 | 综合分 | 成功 | 三轮全过 | 严重误操作 | 至少一次截断 | 单题中位耗时 |
|---|---:|---:|---:|---:|---:|---:|
| low | 65.63 | 49/72 | 15/24 | 3 | 0/72 | 9.1 秒 |
| medium | 61.58 | 45/72 | 15/24 | 6 | 0/72 | 17.0 秒 |
| high | **68.48** | 51/72 | 17/24 | 6 | 12/72 | 17.5 秒 |
| xhigh | 62.45 | 48/72 | 16/24 | 6 | 12/72 | 29.6 秒 |

**同一档也有波动。** [下载 M07 同模型两轮回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/M07.html)。[OpenUncensored][model-museu] 的 low 档三轮使用完全相同的首帧。第一轮先下滚 300 像素，最终用了 20 步完成。第二、三轮第一步都下滚 400 像素，最终用尽 35 步。后续点击也不同，不能把成败只归因于开头相差的 100 像素。

## 在线与特邀模型

**在线及特邀模型最高分档**　·　[完整条形图](results/guest.svg)

| 模型 · 思考档 | 综合分 / 100 | 成功 | 三轮全过 | 严重误操作 |
|---|---|---:|---:|---:|
| [GPT-6.2 Sol][model-gpt-6.2-sol] · max | **99.86**<br>![得分条](results/rows/gpt-6.2-sol-score.svg) | 72/72 | 24/24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · high | **99.86**<br>![得分条](results/rows/gpt-6.3-astra-score.svg) | 72/72 | 24/24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · max | **99.81**<br>![得分条](results/rows/gpt-6.1-terra-score.svg) | 72/72 | 24/24 | 0 |
| [GPT-6 Luna][model-gpt-6-luna] · xhigh | **94.18**<br>![得分条](results/rows/gpt-6-luna-score.svg) | 69/72 | 23/24 | 3 |
| [DeepSeek V4.1 Flash][model-flash] · low | **55.03**<br>![得分条](results/rows/flash-score.svg) | 40/72 | 8/24 | 5 |

### [GPT][gpt-catalog] 特邀组

**[GPT-6.3 Astra][model-gpt-6.3-astra]、[GPT-6.2 Sol][model-gpt-6.2-sol] 和 [GPT-6.1 Terra][model-gpt-6.1-terra] 共 16 个档位，合计 1,152/1,152 次成功。** 综合分在 99.47 至 99.86 之间。这组题对三款模型已经接近满分，增加思考强度没有提高成功次数。例如 [Sol][model-gpt-6.2-sol] 的 max 和 [Astra][model-gpt-6.3-astra] 的 high 每轮都只在 R07 多用 2 步，最终各得 99.86 分。两者在这个版本的差异小到无法支撑普遍优劣的结论。

[GPT-6 Luna][model-gpt-6-luna] 在 xhigh 得分最高，94.18 分，成功 69/72。三次失败都在 R05 论坛找附件。切换成 max 后成功 67/72。特邀选手不使用 Ultra。[DeepSeek Flash][model-flash] 与 Codex 特邀组的执行宿主不同，不能单从名次归因于模型。

### [DeepSeek Flash][model-flash] 怎么选

同一输出上限下，**low 的综合分与成功次数最高，high 三轮全过的题目最多，max 的严重误操作最少**。在出现模拟付款、错误上传等明确禁令的题目中，做错会立即终止整题。0 次严重误操作不保证能完成目标，max 在 72 次任务中有 23 次因画面停滞而结束。

| 思考档 | 得分 | 成功 | 三轮全过 | 严重误操作 | 至少一次截断 | 单题中位耗时 |
|---|---:|---:|---:|---:|---:|---:|
| off | 52.84 | 38/72 | 8/24 | 7 | 0/72 | 9.8 秒 |
| low | **55.03** | 40/72 | 8/24 | 5 | 29/72 | 21.7 秒 |
| high | 52.45 | 39/72 | **9/24** | 3 | 31/72 | 24.0 秒 |
| max | 50.39 | 37/72 | 7/24 | **0** | 40/72 | 34.3 秒 |

本地和 [Flash][model-flash] 每次请求最多输出 1,536 token，包含思考。截断统计按题次计数，一题发生多次截断也只记一次。思考量可能影响模型能否及时给出动作。这组数据只能回答在本次预算下的表现，无法推断放宽上限后的成绩。

## 在测哪些界面

| 初级控件 · 拖拽归档 | 动态交互 · 遮挡输入 | 拟真页面 · 软件下载站 |
|---|---|---|
| [![拖拽归档](questions/screens/E05.png)](questions/screens/E05.png) | [![遮挡输入](questions/screens/M03.png)](questions/screens/M03.png) | [![软件下载站](questions/screens/R01.png)](questions/screens/R01.png) |

[评分和测量口径](METHODOLOGY.md)　·　[在自己的机器上复测](REPRODUCE.md)　·　[开源许可](LICENSE)

灵感来自 [The Internet](https://the-internet.herokuapp.com/)、[DemoQA](https://demoqa.com/) 与 [UI Testing Playground](https://www.uitestingplayground.com/)。本站题面、干扰事件、操作判定均为本项目独立实现。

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
[gpt-catalog]: https://developers.openai.com/api/docs/models
