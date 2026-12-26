# R.C.A. Computer-Use Bench

**Reasoning & Computing Agent**　·　面向中文用户的纯视觉电脑操作横评　·　v1.0

> **首轮横评进行中。** 本次发布包含 21 个已经完成三轮的配置，共 1,512 个题次。完整计划覆盖 15 款模型、63 个独立思考档、4,536 个题次。其余档位跑完后更新，不把缺测当作零分。

用户在屏幕上能看到什么，参赛模型就看到什么。选手根据截图决定点击、拖放、滚动、输入、等待或停止。执行端只允许对隔离练习场施加上述输入，不能访问用户桌面或真实网站。判分端检查实际状态，单纯回复「已完成」不能得分。

- [24 道公开题目及原始截图](questions/README.md)　·　[练习场](views/arena.html)　·　[模型、量化和文件指纹](models/README.md)
- 本地引擎使用单张 RTX PRO 6000 Blackwell Workstation Edition。8GB、16GB、16GB+ 是建议配置组别。Qwen4 的两种 Strata 配置按约定归在 8GB 组，另列实际占用。
- 每题重新初始化。三次题面和障碍相同，初级、动态交互、情境挑战分别占 25%、35%、40%。正式榜以任务表现优先，另报成功率和稳定性。
- 本地均速以 JonathanColetti Qwen3.8-27B Uncensored Q5_K_M（带 MTP）的各有效档实测汇总为 100%。只在本机进度面板显示具体 TPS。云端不估算显存。
- DeepSeek Harness 通过受限视觉工具执行本地和 DeepSeek 选手的决策。GPT 特邀使用 Codex 子代理单列。没有高级题，所有参与者的题面完全相同。

## 阶段成绩

[逐档成绩表](results/README.md)　·　[下载交互成绩册](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/results/index.html)　·　[汇总 CSV](results/ranking.csv)　·　[动作记录](results/traces.json)

将成绩册保存为 HTML 后直接在浏览器打开。展开「按具体任务和可用显存选本地模型」，选择需要的操作，再填写扣除系统和其他应用后留给模型的显存。每张卡上都有这项任务的三轮成功次数、严重误操作次数和用时中位数。没有一次成功的配置不会被推荐。综合榜还能按组别、量化、思考档和稳定性筛选。

**先看成功率，再看误操作。** JonathanColetti Qwen3.8-27B Q5_K_M 已跑完 288 次。xhigh 得 82.39 分，low 得 81.80 分，两档都完成 60/72，三轮稳定通过相同的 20 题。xhigh 的严重误操作从 low 的 6 次减到 3 次。分差主要值得放到具体任务中看。

- 在 R08 模拟文件传递中，low 三次都错传文件，xhigh 三次都耗尽步数。两档都不适合直接放手交付文件。
- 在 R06 软件设置中，low 三轮都用 6 步，xhigh 三轮都用 59 步。两档的解码速度仅相差 3.2 个百分点，实际等待却会因反复点击而拉长。
- [下载 R06 两档并排回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/R06.html)。在本机打开 HTML，拖动进度条可观察每一步操作。也可以[自己生成任意两档的回放](REPRODUCE.md#逐步对照两份操作记录)。

**使用 Qwen3.5-9B Q4_K_M 时建议打开思考。** 两档的进程峰值均为 7.70 GiB，8GB 显卡还需给桌面和其他软件留空间。开启思考后，出现无效动作的题次由 63 降到 27。其中，所有计步动作都无效的情况由 24 次降到 0 次。输出格式、坐标或动作参数不符合接口都会产生无效动作。

| 思考档 | 得分 | 成功 | 三轮全过 | 严重误操作 | 解码速度 | 单题中位耗时 | 单题 P90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| on | **74.77** | 57/72 | 19/24 | 6 | 168.2% | 6.4 秒 | 64.2 秒 |
| off | 18.05 | 12/72 | 4/24 | 6 | 165.2% | 4.7 秒 | 14.7 秒 |

完成任务的时间还取决于生成量和操作次数。耗时包含失败尝试，早早停滞也可能缩短用时。两档在 R04 购物车与 R05 论坛附件中均三轮触发严重误操作，建议保留人工确认。9B 的 on 档在 R08 文件传递中连续三次用 13 步完成，超过了同题未成功的 27B 基准模型。[下载 R08 并排回放](https://github.com/nanbo0ne/RCA-Computer-Use-Bench/raw/refs/heads/main/examples/R08.html)。

![本地单卡组阶段数据](results/local.svg)

**GPT-6.3 Astra、GPT-6.2 Sol 和 GPT-6.1 Terra 的 low、medium 和 high 均为 72/72，合计 648 次成功。** 这套基础和中级题在高分段的区分能力有限，更适合看具体任务稳定性。DeepSeek Flash 与 Codex 特邀组的执行宿主不同，不能单从名次归因于模型。

![特邀与在线选手阶段数据](results/guest.svg)

## 在测哪些界面

| 初级控件 · 拖拽归档 | 动态交互 · 遮挡输入 | 拟真页面 · 软件下载站 |
|---|---|---|
| [![拖拽归档](questions/screens/E05.png)](questions/screens/E05.png) | [![遮挡输入](questions/screens/M03.png)](questions/screens/M03.png) | [![软件下载站](questions/screens/R01.png)](questions/screens/R01.png) |

[评分和测量口径](METHODOLOGY.md)　·　[在自己的机器上复测](REPRODUCE.md)　·　[开源许可](LICENSE)

灵感来自 [The Internet](https://the-internet.herokuapp.com/)、[DemoQA](https://demoqa.com/) 与 [UI Testing Playground](https://www.uitestingplayground.com/)。本站题面、干扰事件、操作判定均为本项目独立实现。
