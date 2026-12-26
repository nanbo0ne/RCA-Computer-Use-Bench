# R.C.A. Computer-Use Bench

**Reasoning & Computing Agent**　·　面向中文用户的纯视觉电脑操作横评　·　v1.0

> 首轮横评正在运行。15 个模型，63 个独立思考档，共 4,536 次任务。只有三轮齐全、判分和首屏一致性通过检查的选手才进入正式榜。

用户在屏幕上能看到什么，参赛模型就看到什么。选手根据截图决定点击、拖放、滚动、输入、等待或停止。执行端只允许对隔离练习场施加上述输入，不能访问用户桌面或真实网站。判分端检查实际状态，单纯回复「已完成」不能得分。

- [24 道公开题目](views/tests.json)　·　[练习场](views/arena.html)　·　[参赛模型与量化](rca/roster.py)
- 本地引擎使用单张 RTX PRO 6000 Blackwell Workstation Edition。8GB、16GB、16GB+ 是建议配置组别。Qwen4 的两种 Strata 配置按约定归在 8GB 组，另列实际占用。
- 每题重新初始化。三次题面和障碍相同，初级、动态交互、情境挑战分别占 25%、35%、40%。正式榜以任务表现优先，另报成功率和稳定性。
- 本地均速以 JonathanColetti Qwen3.8-27B Uncensored Q5_K_M（带 MTP）的各有效档实测汇总为 100%。只在本机进度面板显示具体 TPS。云端不估算显存。
- DeepSeek Harness 通过受限视觉工具执行本地和 DeepSeek 选手的决策。GPT 特邀使用 Codex 子代理单列。没有高级题，所有参与者的题面完全相同。

[评分和测量口径](METHODOLOGY.md)　·　[在自己的机器上复测](REPRODUCE.md)　·　[开源许可](LICENSE)

灵感来自 [The Internet](https://the-internet.herokuapp.com/)、[DemoQA](https://demoqa.com/) 与 [UI Testing Playground](https://www.uitestingplayground.com/)。本站题面、干扰事件、操作判定均为本项目独立实现。
