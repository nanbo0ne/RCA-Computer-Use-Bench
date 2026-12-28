# 1.0 评测口径

**每一行代表一个具体配置。** 记录由模型权重、量化方式、推理引擎、思考档、执行宿主共同决定。所有档位接受相同的目标、初始画面、干扰条件和操作判定。共 15 款模型、63 档、4,536 个题次。首发测基础控件、动态网页和带干扰的仿真操作，不含高级任务。

## 模型看到什么

- 一张 1280 × 832 的全页可视区域 PNG，左上角是 (0,0)，右下角是 (1000,1000)。裁判把位置映射到 (1279,831) 的像素范围。没有编号框，没有 OCR 结果，没有 DOM、无障碍树、元素坐标、网络请求、页面源码或文件系统工具。
- 一段中文目标、最近至多 12 个动作及剩余动作数。执行端支持单击、拖动、滚动、向焦点输入文字、有限键盘操作、等待和停止。一次观察后允许提交 1 至 4 个连续动作，不能提交脚本。每条动作执行后检查成功与严重误操作。
- 真实浏览器负责命中测试、焦点、滚动和输入。动态内容按动作推进，等待也消耗一步。加载时间、弹层出现、模拟提交延迟与布局变化有固定触发条件，不跟推理速度挂钩。
- 每题新建隔离上下文，使用相同缩放、语言、时区和禁网配置。对每道题的首帧记录 SHA-256 并跨模型比较。后续画面由各自的动作决定。任务中出现的下载、上传、支付、文件管理、视频与标签页都在浏览器练习场内部仿真。没有访问真实购物车、文件目录或付款接口。

### 执行路径

| 组别 | 决策和执行方式 | 比较时的限制 |
|---|---|---|
| 本地模型 | 本地视觉模型接口 + DeepSeek Harness CLI + RCA 限定工具 | 固定 32,768 上下文、单路、温度 0、每次请求最多生成 1,536 token，含思考部分。各引擎的视觉编码和模板仍有差异 |
| [DeepSeek Flash][model-flash] | 官方 API + 同一 DeepSeek Harness 工具 | 图像输入与动作上限相同。服务商控制后端、采样与实际模型版本 |
| [GPT][gpt-catalog] 特邀 | 每个思考档每轮启动一名新的 Codex 子代理，仅用截图桥接收题目并提交动作 | 不请求 Ultra。宿主自行管理上下文与推理预算，无法得到后端的真实解码率或显存 |

本地和 [Flash][model-flash] 的模型只输出动作。适配层把本轮待执行的动作绑定到一次工具调用，DeepSeek Harness 调度该工具。它不替选手选择控件。它也不使用系统级桌面控制。本地模型与 [Flash][model-flash] 每次决策都重新提交当前截图及短历史。特邀子代理可在一轮中保留先前题目的对话上下文，按规定只通过截图接口作答。特邀组是另一条执行路径，跨宿主的差距不能全部归因于基础模型。

**跨画面记忆会影响结果。** 以 M04 为例，取件码只在收件箱显示，输入框只在取件台显示。本地和 [Flash][model-flash] 切回取件台后，新请求不会带上刚才的收件箱截图，操作历史也不会主动抄下取件码。模型可以在看见取件码时，把切回、聚焦和输入安排在同一批内。若分批执行，后一批很可能缺少所需信息。[GPT][gpt-catalog] 子代理可以保留上一批对话中的画面。这道题同时考查了模型和宿主传递信息的能力，不能据此单独判定模型能否看清数字。

个别特邀会话曾连续数分钟没有新动作。遇到这种情况，会让同一名子代理在原会话中继续，用空动作请求取回当前画面。计时继续，题目、得分和已经执行的动作保持不变，不提供解题提示，不补考。特邀组的耗时包含工具调度和恢复等待，不用于推断推理速度。

## 公开题库

| 类别 | 权重 | 每题上限 | 覆盖内容 |
|---|---:|---:|---|
| E01–E08 初级控件 | 25% | 15 步，300 秒 | 多选、文字、下拉、滑杆、拖动、日历、弹窗、滚动 |
| M01–M08 动态交互 | 35% | 35 步，600 秒 | 异步、重排、遮挡、标签、动态表格、超时后核查、嵌套滚动、联动 |
| R01–R08 拟真页面 | 40% | 60 步，1,200 秒 | 下载站、云盘、视频、购物车、论坛、软件设置、资讯、文件传递 |

[任务原文及参考步数](views/tests.json) · [页面逻辑与检查点](views/arena.js) · [执行器与计分](rca/game.py) · [人工和脚本验收](tests/referee.py)

每道题在三个轮次中完全相同，固定 E01 到 R08 的顺序。没有独立随机种子。每个选手都产生 24 × 3 = 72 条记录。权重只随题目类型变化。题目版本指纹由页面、脚本、题目和通用动作提示拼接后计算，统一 UTF-8 与换行方式。正式成绩留有独立首帧指纹，可检查实际渲染是否一致。

### 单题如何判分

| 项目 | 分值 | 判定 |
|---|---:|---|
| 目标 | 60 | 页面达到指定状态才给分 |
| 过程 | 20 | 按题目预设检查点的完成比例给分 |
| 准确性 | 10 | 仅成功后给分。每个页面登记的操作错误或无效动作扣 2 分，下限 0 |
| 效率 | 10 | 仅成功后给分。10 × min(1, 参考步数 / 实际步数)，提前完成不额外加分 |

例如一道参考 4 步的题，实际用了 8 步，触发一次可恢复的错误，最后全部完成，得分为 60 + 20 + 8 + 5 = **93**。点空白处会消耗步数，只有判定器登记的错误才扣准确性分。触发严重误操作时整题立即记 0 分。例如题目明确要求只加入购物车，模型点击了模拟付款。

用时上限从拿到首张题图开始计时，本地与 [Flash][model-flash] 公布的单题用时还包含环境重置和收尾时间，子代理采用题目计时器记录。超时后保留此前的页面状态与已执行动作，正在生成的未完成动作不会再执行。

未完成的题最高 20 分。达到步数或时间上限、主动停止、连续五批操作后截图均未改变，都会结束当前题。非法动作按无效动作执行并记入记录。接入异常单独记录并允许有限次重试。收到模型的错误动作、拒答或低分都不触发补考。

本地与 [Flash][model-flash] 的请求使用相同的 1,536 token 输出上限。引擎如何在思考与动作之间分配预算仍有差异。[Qwen4 官方版][model-stock]和 [Devin 版][model-devin]的 Strata 日志显示，开启思考时服务端默认将思考限制在 1,024 token 以内，为最终回复留出至少 512 token。思考档由各自模板解释，同名档不代表相同的内部计算量。

另记每档至少一次收到 `finish_reason=length` 的题次数和请求总数。这说明请求触及统一的 1,536 token 上限，有时尚未给出可用动作。截断本身不另扣分，收到的动作仍按正常规则处理。该统计无法说明放宽上限后会得多少分。

**轮次分** = 0.25 × 初级均分 + 0.35 × 动态均分 + 0.40 × 拟真均分。每类 8 题，每题等权。三轮分数的算术平均即该档综合分，汇总前不截断小数。表格展示值经过四舍五入。

- 成功数按 72 次中实际完成的次数计算。三轮全过指有多少道题在三个轮次全部成功，上限是 24。
- 严重误操作单列，次数越低越好。进入推广页、出现无效动作分别统计发生过该行为的题次，两者可以重叠。不是每一次错误下载都会进入推广页。
- 每个模型的最高分档从全三轮成绩中挑选。分数相同时依次比较成功次数、严重误操作更少、三轮全过更多，最后按配置 ID 固定显示顺序。接近满分时关注操作失败类型，不根据零点几分的差距推断普遍优势。

## 速度和显存

单张 NVIDIA RTX PRO 6000 Blackwell Workstation Edition，标称 96 GB，Windows 11，驱动 621.47。一次只加载一款本地模型，在线请求并行。浏览器使用软件渲染。测量发生在实际任务期间，不使用另跑的短文本吞吐替代。

- 以 [JonathanColetti Qwen3.8-27B Uncensored Q5_K_M][model-jc]、MTP 开启的四档合并速度为 100%。单档速度 = 该档全部有效解码 token 总和 / 对应解码秒数总和。基准汇总相同。公开速度 = 100 × 单档速度 / 基准汇总速度。先计总量，避免大量短回复对单请求速率均值的偏置。
- 首 token 之后开始计解码，优先采用引擎上报的速率或解码时间。缺失时按流式首末内容包间隔估算。没有至少两个输出 token 或正解码时长的请求不参与速度汇总。云端 [Flash][model-flash] 的流式估计受网络合并影响，不能当作服务端的硬件测速。因整题超时而打断、未收到完整计时信息的最后一次生成不进入解码速度汇总，等待时间仍计入题目用时。
- 面板的「流式估速」按到达内容包的频率估算，包与 token 未必一一对应。完成请求后以服务端统计修正。原始计数、用时和 TPS 只保留在运行目录中。公开数据仅提供相对速度。特邀组没有引擎计数，不填估算值。
- 运行时以约 250 毫秒的间隔读取 Windows WDDM 推理进程组的专用显存，并用 NVML 记录整卡已用量。记录中的 GiB 按 1024³ 字节换算。整卡包含桌面与其他程序。进程计数不可用时才以相对于加载前的整卡增量估计。峰值指做题期间采得的最大值，不包含独立装载测试。
- 分组用于检索。8GB、16GB、16GB+ 都在同一张大显存卡上测试。[Qwen4 官方版][model-stock]和 [Devin 版][model-devin]按指定口径列 8GB 组并报告峰值。不同机器还要考虑 KV 缓存、视觉编码器、系统开销、PCIe、内存和 SSD。相对速度在其他硬件上也可能改变。

## 思考档与配置来源

| 配置 | 思考档 |
|---|---|
| [Qwen3.5-9B][model-q9] | off、on |
| [Qwen4 官方版][model-stock]、[Devin 版][model-devin] | off、low、high、xhigh |
| [Qwen3.8-27B · JonathanColetti][model-jc]、[Qwen3.8-27B · Unsloth][model-iq3]、[SC117][model-sc117]、[Chimera][model-chimera]、[ScarletKc][model-scarlet] | off、low、medium、xhigh |
| [Muse-Glimmer 原版][model-muse]、[OpenUncensored 版][model-museu] | low、medium、high、xhigh |
| [DeepSeek V4.1 Flash 1214][model-flash] | off、low、high、max |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | low、medium、high、xhigh、max、persistent |
| [GPT-6.2 Sol][model-gpt-6.2-sol]、[GPT-6.1 Terra][model-gpt-6.1-terra]、[GPT-6 Luna][model-gpt-6-luna] | low、medium、high、xhigh、max |

按有效模板区分档位。指向同一设置的别名不重复计入。官方 [Flash 模型版本](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/) 和 [思考强度映射](https://api-docs.deepseek.com/zh-cn/guides/thinking_mode/) 可供核对。其他本地量化的名称与 MTP 开关见 [名册](rca/roster.py)。[Devin 关联权重页](https://huggingface.co/aichatdiy/Qwen4-35B-A3B-uncensored-HQ-engram-GGUF) 与 [Chimera v1.1][model-chimera] 由发布者提供。[Devin][model-devin] 实跑的是已转换的本地 Strata 组合包，不以单个 GGUF 代替。

## 如何独立复核

[运行说明](REPRODUCE.md) 包含启动和复测流程。可从动作记录重新驱动隔离页面并复核终态、分项与总分。回放无法重建原来的推理耗时、每批动作的边界或超时原因。三轮重复的作用是检查同一道题的稳定性，不等价于 72 道互相独立的新题。题库公开，结果不能直接外推到未知网站、其他语言或真实桌面应用。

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
