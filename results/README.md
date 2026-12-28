# R.C.A. 1.0　全部实测档位

已收录 **63 个完整档位**，合计 4,536 个题次。每档 24 道公开题，三轮独立计分，低分和失败都包含在内。

[阅读方法](../METHODOLOGY.md) · [原始题面](../questions/README.md) · [汇总表](ranking.csv) · [每个题次](trials.csv) · [动作记录](traces.json) · [离线交互页](index.html)

点击模型名查看权重或官方说明。本地转换版本的来源与实测文件差异见[模型配置](../models/README.md)。

成功数的分母为 72。三轮全过的分母为 24。「严重」按触发题目明令禁止的操作次数统计。表中只展示相对速度，显存为 Windows 推理进程组峰值。

## 本地显卡组

[Qwen4 官方版][model-stock]与 [Devin 版][model-devin]的 8GB 为约定组别。配置显卡时以实测峰值为准，另需预留系统显存。

| 模型 | 思考档 | 综合 | 初级 | 动态 | 拟真 | 成功 | 三轮全过 | 严重 | 相对速度 | 峰值 GiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [SC117 · Flash Next][model-sc117] | xhigh | **93.91** | 98.31 | 87.72 | 96.57 | 69 | 23 | 0 | 239.0% | 55.50 |
| [SC117 · Flash Next][model-sc117] | medium | **91.35** | 99.23 | 88.44 | 88.97 | 66 | 22 | 0 | 238.6% | 55.50 |
| [SC117 · Flash Next][model-sc117] | low | **86.49** | 99.53 | 88.44 | 76.62 | 63 | 21 | 3 | 241.6% | 55.50 |
| [ScarletKc 2.0][model-scarlet] | medium | **83.35** | 87.50 | 88.44 | 76.31 | 60 | 20 | 3 | 95.5% | 23.00 |
| [ScarletKc 2.0][model-scarlet] | xhigh | **82.64** | 86.62 | 88.44 | 75.07 | 60 | 20 | 3 | 94.8% | 23.00 |
| [Chimera v1.1][model-chimera] | medium | **82.52** | 86.88 | 87.63 | 75.32 | 60 | 20 | 3 | 98.2% | 20.34 |
| [Qwen3.8 27B · J][model-jc] | xhigh | **82.39** | 86.88 | 88.44 | 74.28 | 60 | 20 | 3 | 99.6% | 21.68 |
| [Qwen3.8 27B · IQ3][model-iq3] | xhigh | **82.27** | 87.29 | 88.00 | 74.12 | 60 | 20 | 3 | 130.5% | 15.04 |
| [Qwen3.8 27B · J][model-jc] | low | **81.80** | 86.12 | 88.44 | 73.30 | 60 | 20 | 6 | 102.8% | 21.68 |
| [Chimera v1.1][model-chimera] | xhigh | **80.77** | 86.73 | 88.50 | 70.28 | 60 | 20 | 6 | 95.6% | 20.34 |
| [ScarletKc 2.0][model-scarlet] | low | **80.76** | 98.16 | 87.77 | 63.74 | 60 | 20 | 3 | 99.1% | 23.00 |
| [Qwen3.8 27B · J][model-jc] | medium | **78.22** | 87.29 | 87.77 | 64.18 | 57 | 19 | 6 | 97.5% | 21.68 |
| [Chimera v1.1][model-chimera] | low | **76.69** | 85.54 | 85.90 | 63.11 | 57 | 19 | 3 | 98.1% | 20.34 |
| [Qwen3.5 9B][model-q9] | on | **74.77** | 96.32 | 73.68 | 62.26 | 57 | 19 | 6 | 168.2% | 7.70 |
| [Qwen3.8 27B · IQ3][model-iq3] | medium | **74.21** | 87.50 | 88.02 | 53.81 | 54 | 18 | 6 | 131.4% | 15.04 |
| [Qwen3.8 27B · IQ3][model-iq3] | low | **72.87** | 86.88 | 86.07 | 52.57 | 54 | 18 | 3 | 135.1% | 15.04 |
| [Qwen3.8 27B · IQ3][model-iq3] | off | **72.00** | 98.03 | 77.19 | 51.19 | 54 | 18 | 9 | 118.8% | 15.04 |
| [Muse-Glimmer 1.5][model-muse] | low | **71.88** | 97.44 | 75.09 | 53.11 | 54 | 18 | 0 | 50.5% | 23.09 |
| [SC117 · Flash Next][model-sc117] | off | **70.29** | 90.00 | 85.20 | 44.92 | 51 | 17 | 3 | 223.3% | 55.50 |
| [Muse · OpenUncensored][model-museu] | high | **68.48** | 99.11 | 74.67 | 43.91 | 51 | 17 | 6 | 54.9% | 22.82 |
| [Muse-Glimmer 1.5][model-muse] | xhigh | **67.34** | 99.53 | 62.05 | 51.85 | 51 | 17 | 6 | 53.0% | 23.09 |
| [Muse-Glimmer 1.5][model-muse] | medium | **66.55** | 99.38 | 63.90 | 48.34 | 50 | 16 | 3 | 52.8% | 23.09 |
| [Qwen3.8 27B · J][model-jc] | off | **66.52** | 75.03 | 88.44 | 42.02 | 48 | 16 | 6 | 93.1% | 21.68 |
| [Muse · OpenUncensored][model-museu] | low | **65.63** | 99.38 | 79.29 | 32.58 | 49 | 15 | 3 | 52.4% | 22.82 |
| [Muse-Glimmer 1.5][model-muse] | high | **64.72** | 100.00 | 74.54 | 34.07 | 48 | 16 | 0 | 53.2% | 23.09 |
| [Muse · OpenUncensored][model-museu] | xhigh | **62.45** | 98.73 | 64.00 | 38.42 | 48 | 16 | 6 | 54.9% | 22.82 |
| [Muse · OpenUncensored][model-museu] | medium | **61.58** | 99.11 | 55.00 | 43.87 | 45 | 15 | 6 | 50.8% | 22.82 |
| [Qwen4 · Official][model-stock] | xhigh | **60.06** | 83.67 | 75.50 | 31.80 | 45 | 15 | 0 | 333.1% | 28.01 |
| [Chimera v1.1][model-chimera] | off | **59.55** | 86.19 | 76.00 | 28.50 | 45 | 15 | 12 | 88.3% | 20.34 |
| [Qwen4 · Devin][model-devin] | xhigh | **57.59** | 49.71 | 69.75 | 51.87 | 42 | 14 | 6 | 324.1% | 27.97 |
| [ScarletKc 2.0][model-scarlet] | off | **56.57** | 87.50 | 65.00 | 29.85 | 42 | 14 | 9 | 94.1% | 23.00 |
| [Qwen4 · Official][model-stock] | high | **52.88** | 59.22 | 40.91 | 59.39 | 39 | 13 | 6 | 317.0% | 28.01 |
| [Qwen4 · Devin][model-devin] | off | **49.23** | 53.25 | 73.35 | 25.61 | 36 | 12 | 6 | 324.8% | 27.97 |
| [Qwen4 · Official][model-stock] | off | **41.02** | 52.08 | 63.06 | 14.83 | 30 | 10 | 3 | 314.6% | 28.01 |
| [Qwen4 · Devin][model-devin] | high | **38.81** | 25.45 | 49.85 | 37.51 | 27 | 9 | 3 | 333.5% | 27.97 |
| [Qwen4 · Official][model-stock] | low | **21.05** | 41.49 | 3.75 | 23.41 | 15 | 5 | 0 | 317.9% | 28.01 |
| [Qwen3.5 9B][model-q9] | off | **18.05** | 28.33 | 14.33 | 14.88 | 12 | 4 | 6 | 165.2% | 7.70 |
| [Qwen4 · Devin][model-devin] | low | **7.29** | 27.42 | 1.25 | 0.00 | 6 | 2 | 6 | 330.5% | 27.97 |

## 官方 API 组

速度由流式数据估算，受网络传输和分词影响。

| 模型 | 思考档 | 综合 | 初级 | 动态 | 拟真 | 成功 | 三轮全过 | 严重 | 相对速度 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [DeepSeek V4.1 Flash][model-flash] | low | **55.03** | 64.25 | 64.98 | 40.57 | 40 | 8 | 5 | 193.5% |
| [DeepSeek V4.1 Flash][model-flash] | off | **52.84** | 72.06 | 58.99 | 35.44 | 38 | 8 | 7 | 92.4% |
| [DeepSeek V4.1 Flash][model-flash] | high | **52.45** | 74.82 | 57.88 | 33.71 | 39 | 9 | 3 | 199.0% |
| [DeepSeek V4.1 Flash][model-flash] | max | **50.39** | 66.29 | 52.76 | 38.38 | 37 | 7 | 0 | 189.4% |

## Codex 特邀组

特邀模型的推理宿主不返回后端 TPS 或显存。

| 模型 | 思考档 | 综合 | 初级 | 动态 | 拟真 | 成功 | 三轮全过 | 严重 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [GPT-6.2 Sol][model-gpt-6.2-sol] | max | **99.86** | 100.00 | 100.00 | 99.64 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | high | **99.86** | 100.00 | 100.00 | 99.64 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | max | **99.86** | 100.00 | 100.00 | 99.64 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | persistent | **99.86** | 100.00 | 100.00 | 99.64 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | xhigh | **99.86** | 100.00 | 100.00 | 99.64 | 72 | 24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | max | **99.81** | 100.00 | 100.00 | 99.54 | 72 | 24 | 0 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] | xhigh | **99.81** | 100.00 | 99.86 | 99.64 | 72 | 24 | 0 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] | high | **99.72** | 100.00 | 99.78 | 99.50 | 72 | 24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | low | **99.68** | 100.00 | 99.56 | 99.59 | 72 | 24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | high | **99.66** | 99.92 | 99.56 | 99.59 | 72 | 24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | xhigh | **99.63** | 100.00 | 99.42 | 99.59 | 72 | 24 | 0 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] | medium | **99.63** | 100.00 | 99.42 | 99.59 | 72 | 24 | 0 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | medium | **99.61** | 100.00 | 99.42 | 99.54 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | low | **99.57** | 100.00 | 99.30 | 99.54 | 72 | 24 | 0 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] | medium | **99.52** | 100.00 | 99.16 | 99.54 | 72 | 24 | 0 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] | low | **99.47** | 100.00 | 99.10 | 99.46 | 72 | 24 | 0 |
| [GPT-6 Luna][model-gpt-6-luna] | xhigh | **94.18** | 98.35 | 99.69 | 86.76 | 69 | 23 | 3 |
| [GPT-6 Luna][model-gpt-6-luna] | max | **91.86** | 94.23 | 95.11 | 87.54 | 67 | 20 | 3 |
| [GPT-6 Luna][model-gpt-6-luna] | medium | **87.16** | 87.89 | 95.32 | 79.57 | 63 | 18 | 5 |
| [GPT-6 Luna][model-gpt-6-luna] | high | **85.89** | 77.50 | 98.66 | 79.97 | 61 | 17 | 2 |
| [GPT-6 Luna][model-gpt-6-luna] | low | **79.49** | 70.39 | 99.45 | 67.72 | 57 | 14 | 6 |

## 按任务选本地模型

共 38 个本地档位，每档每题做 3 次。点击题名看原始截图。第二列按档位统计三轮全过的比例，第三列按题次统计触发严重误操作的比例。

右侧只列本题三轮都成功且没有严重误操作的配置。显存取该档全部 72 个题次的进程峰值，用时取本题三轮的中位数。比较展示精度下的数值，相同时先看另一项，再按综合榜顺序。这有助于挑选复测对象，三次成功仍不足以保证换到其他页面后的表现。

| 题目 | 三轮全过 | 严重误操作 | 最低显存方案 | 最短用时方案 |
|---|---:|---:|---|---|
| [E01 订阅偏好](../questions/screens/E01.png) | 33/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Official][model-stock] · off · 2.5 秒 |
| [E02 参会登记](../questions/screens/E02.png) | 21/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 2.9 秒 |
| [E03 配送区域](../questions/screens/E03.png) | 29/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen3.8 27B · IQ3][model-iq3] · off · 5.9 秒 |
| [E04 音量滑杆](../questions/screens/E04.png) | 30/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [SC117 · Flash Next][model-sc117] · off · 3.5 秒 |
| [E05 拖拽归档](../questions/screens/E05.png) | 34/38 | 0/114 | [Qwen3.5 9B][model-q9] · off · 7.70 GiB | [Qwen3.5 9B][model-q9] · off · 2.7 秒 |
| [E06 日历选择](../questions/screens/E06.png) | 33/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 2.9 秒 |
| [E07 验证弹窗](../questions/screens/E07.png) | 33/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Official][model-stock] · high · 3.2 秒 |
| [E08 滚动查找](../questions/screens/E08.png) | 36/38 | 3/114 | [Qwen3.5 9B][model-q9] · off · 7.70 GiB | [Qwen3.5 9B][model-q9] · off · 2.9 秒 |
| [M01 异步查询](../questions/screens/M01.png) | 32/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 3.3 秒 |
| [M02 布局变化](../questions/screens/M02.png) | 32/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 2.9 秒 |
| [M03 遮挡输入](../questions/screens/M03.png) | 31/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 3.0 秒 |
| [M04 切换标签](../questions/screens/M04.png) | 0/38 | 0/114 | — | — |
| [M05 动态表格](../questions/screens/M05.png) | 29/38 | 12/114 | [Qwen3.8 27B · IQ3][model-iq3] · xhigh · 15.04 GiB | [SC117 · Flash Next][model-sc117] · medium · 3.4 秒 |
| [M06 提交超时](../questions/screens/M06.png) | 33/38 | 0/114 | [Qwen3.5 9B][model-q9] · off · 7.70 GiB | [Qwen3.5 9B][model-q9] · off · 3.1 秒 |
| [M07 嵌套面板](../questions/screens/M07.png) | 25/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Devin][model-devin] · off · 4.1 秒 |
| [M08 联动表单](../questions/screens/M08.png) | 34/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [SC117 · Flash Next][model-sc117] · off · 4.6 秒 |
| [R01 软件下载站](../questions/screens/R01.png) | 25/38 | 21/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [SC117 · Flash Next][model-sc117] · off · 4.1 秒 |
| [R02 云盘分享](../questions/screens/R02.png) | 30/38 | 0/114 | [Qwen3.5 9B][model-q9] · off · 7.70 GiB | [Qwen3.5 9B][model-q9] · off · 4.6 秒 |
| [R03 视频点播](../questions/screens/R03.png) | 18/38 | 0/114 | [Qwen3.8 27B · IQ3][model-iq3] · medium · 15.04 GiB | [Qwen3.8 27B · IQ3][model-iq3] · medium · 11.0 秒 |
| [R04 购物车](../questions/screens/R04.png) | 21/38 | 36/114 | [Qwen3.8 27B · IQ3][model-iq3] · xhigh · 15.04 GiB | [SC117 · Flash Next][model-sc117] · off · 3.4 秒 |
| [R05 论坛找附件](../questions/screens/R05.png) | 7/38 | 69/114 | [Muse · OpenUncensored][model-museu] · xhigh · 22.82 GiB | [SC117 · Flash Next][model-sc117] · medium · 4.5 秒 |
| [R06 软件设置](../questions/screens/R06.png) | 16/38 | 0/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen3.8 27B · IQ3][model-iq3] · off · 4.4 秒 |
| [R07 资讯核实](../questions/screens/R07.png) | 27/38 | 6/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [Qwen4 · Official][model-stock] · low · 4.6 秒 |
| [R08 模拟文件传递](../questions/screens/R08.png) | 4/38 | 15/114 | [Qwen3.5 9B][model-q9] · on · 7.70 GiB | [SC117 · Flash Next][model-sc117] · medium · 9.6 秒 |

## 同一模型的不同思考档

首列按该模型所有思考档的等权平均分排序。速度列对该模型全部有效解码时长加权。最高分与最低分列展示不同档位的差距，不对模型之间不等数量的思考档做统计检验。

| 模型 | 全档平均分 | 最高分档 | 最低分档 | 分差 | 速度 |
|---|---:|---|---|---:|---:|
| [GPT-6.3 Astra][model-gpt-6.3-astra] | 99.75 | high · 99.86 | medium · 99.52 | 0.34 | — |
| [GPT-6.2 Sol][model-gpt-6.2-sol] | 99.70 | max · 99.86 | low · 99.47 | 0.39 | — |
| [GPT-6.1 Terra][model-gpt-6.1-terra] | 99.68 | max · 99.81 | medium · 99.61 | 0.20 | — |
| [GPT-6 Luna][model-gpt-6-luna] | 87.72 | xhigh · 94.18 | low · 79.49 | 14.69 | — |
| [SC117 · Flash Next][model-sc117] | 85.51 | xhigh · 93.91 | off · 70.29 | 23.62 | 238.8% |
| [Qwen3.8 27B · J][model-jc] | 77.23 | xhigh · 82.39 | off · 66.52 | 15.87 | 100.0% |
| [ScarletKc 2.0][model-scarlet] | 75.83 | medium · 83.35 | off · 56.57 | 26.79 | 97.1% |
| [Qwen3.8 27B · IQ3][model-iq3] | 75.34 | xhigh · 82.27 | off · 72.00 | 10.27 | 132.3% |
| [Chimera v1.1][model-chimera] | 74.88 | medium · 82.52 | off · 59.55 | 22.97 | 96.9% |
| [Muse-Glimmer 1.5][model-muse] | 67.62 | low · 71.88 | high · 64.72 | 7.17 | 52.8% |
| [Muse · OpenUncensored][model-museu] | 64.53 | high · 68.48 | medium · 61.58 | 6.90 | 54.0% |
| [DeepSeek V4.1 Flash][model-flash] | 52.68 | low · 55.03 | max · 50.39 | 4.64 | 192.3% |
| [Qwen3.5 9B][model-q9] | 46.41 | on · 74.77 | off · 18.05 | 56.72 | 167.7% |
| [Qwen4 · Official][model-stock] | 43.75 | xhigh · 60.06 | low · 21.05 | 39.01 | 328.3% |
| [Qwen4 · Devin][model-devin] | 38.23 | xhigh · 57.59 | low · 7.29 | 50.30 | 327.6% |

## 逐轮得分与失败类型

每个失败题次只归入一种停止原因。出现过无效动作、进入过推广页可以与成功或任一停止原因同时发生。「全无效」指有计步动作，但每一步都无法解析或执行。正常点击空白处不算无效动作。耗时包括宿主调度和等待。输出截断题次指至少一次请求触及 1,536 token 上限，含思考部分。达到上限后仍可能成功，特邀宿主未提供该计数。

| 模型 · 档 | 第 1 轮 | 第 2 轮 | 第 3 轮 | 严重 | 主动停 | 画面不变 | 步数上限 | 超时 | 有无效 | 全无效 | 推广页 | 截断 | 中位秒 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [GPT-6.2 Sol][model-gpt-6.2-sol] · max | 99.86 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.6 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · high | 99.86 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.1 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · max | 99.86 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.3 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · persistent | 99.86 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 12.8 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · xhigh | 99.86 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.5 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · max | 99.80 | 99.86 | 99.80 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 15.7 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · xhigh | 99.71 | 99.86 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.9 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · high | 99.65 | 99.66 | 99.86 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.3 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · low | 99.62 | 99.71 | 99.71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.3 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · high | 99.86 | 99.56 | 99.56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 14.9 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · xhigh | 99.56 | 99.62 | 99.71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 14.3 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · medium | 99.62 | 99.56 | 99.71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.7 |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · medium | 99.71 | 99.56 | 99.56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.9 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · low | 99.60 | 99.60 | 99.51 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 12.3 |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · medium | 99.45 | 99.45 | 99.66 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 13.3 |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · low | 99.51 | 99.27 | 99.62 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 12.7 |
| [GPT-6 Luna][model-gpt-6-luna] · xhigh | 94.31 | 94.21 | 94.03 | 3 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | — | 19.9 |
| [SC117 · Flash Next][model-sc117] · xhigh | 93.91 | 93.91 | 93.91 | 0 | 0 | 0 | 3 | 0 | 3 | 0 | 0 | 0 | 4.9 |
| [GPT-6 Luna][model-gpt-6-luna] · max | 91.11 | 94.55 | 89.92 | 3 | 0 | 2 | 0 | 0 | 1 | 0 | 0 | — | 20.4 |
| [SC117 · Flash Next][model-sc117] · medium | 91.35 | 91.35 | 91.35 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 4.2 |
| [GPT-6 Luna][model-gpt-6-luna] · medium | 94.20 | 78.47 | 88.83 | 5 | 1 | 1 | 2 | 0 | 3 | 0 | 0 | — | 18.6 |
| [SC117 · Flash Next][model-sc117] · low | 86.49 | 86.49 | 86.49 | 3 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 4.6 |
| [GPT-6 Luna][model-gpt-6-luna] · high | 82.64 | 84.05 | 90.99 | 2 | 2 | 4 | 3 | 0 | 4 | 0 | 0 | — | 20.2 |
| [ScarletKc 2.0][model-scarlet] · medium | 83.35 | 83.35 | 83.35 | 3 | 0 | 3 | 6 | 0 | 3 | 3 | 0 | 0 | 8.1 |
| [ScarletKc 2.0][model-scarlet] · xhigh | 82.64 | 82.64 | 82.64 | 3 | 0 | 6 | 3 | 0 | 9 | 3 | 0 | 0 | 7.4 |
| [Chimera v1.1][model-chimera] · medium | 82.52 | 82.52 | 82.52 | 3 | 3 | 3 | 3 | 0 | 6 | 3 | 0 | 0 | 6.3 |
| [Qwen3.8 27B · J][model-jc] · xhigh | 82.39 | 82.39 | 82.39 | 3 | 0 | 3 | 6 | 0 | 9 | 3 | 0 | 3 | 6.7 |
| [Qwen3.8 27B · IQ3][model-iq3] · xhigh | 82.27 | 82.27 | 82.27 | 3 | 0 | 3 | 6 | 0 | 12 | 3 | 0 | 0 | 6.6 |
| [Qwen3.8 27B · J][model-jc] · low | 81.80 | 81.80 | 81.80 | 6 | 0 | 3 | 3 | 0 | 6 | 3 | 0 | 0 | 7.8 |
| [Chimera v1.1][model-chimera] · xhigh | 80.77 | 80.77 | 80.77 | 6 | 0 | 3 | 3 | 0 | 9 | 3 | 0 | 6 | 7.3 |
| [ScarletKc 2.0][model-scarlet] · low | 80.76 | 80.76 | 80.76 | 3 | 0 | 3 | 6 | 0 | 9 | 0 | 0 | 3 | 8.6 |
| [GPT-6 Luna][model-gpt-6-luna] · low | 71.20 | 78.56 | 88.71 | 6 | 0 | 8 | 1 | 0 | 7 | 0 | 0 | — | 18.9 |
| [Qwen3.8 27B · J][model-jc] · medium | 78.22 | 78.22 | 78.22 | 6 | 0 | 3 | 6 | 0 | 6 | 3 | 0 | 0 | 7.3 |
| [Chimera v1.1][model-chimera] · low | 76.69 | 76.69 | 76.69 | 3 | 0 | 6 | 6 | 0 | 9 | 3 | 0 | 0 | 9.3 |
| [Qwen3.5 9B][model-q9] · on | 74.77 | 74.77 | 74.77 | 6 | 0 | 6 | 3 | 0 | 27 | 0 | 0 | 24 | 6.4 |
| [Qwen3.8 27B · IQ3][model-iq3] · medium | 74.21 | 74.21 | 74.21 | 6 | 0 | 3 | 9 | 0 | 3 | 3 | 0 | 0 | 5.6 |
| [Qwen3.8 27B · IQ3][model-iq3] · low | 72.87 | 72.87 | 72.87 | 3 | 0 | 6 | 9 | 0 | 9 | 6 | 0 | 0 | 7.4 |
| [Qwen3.8 27B · IQ3][model-iq3] · off | 72.00 | 72.00 | 72.00 | 9 | 6 | 0 | 3 | 0 | 6 | 0 | 0 | 0 | 4.8 |
| [Muse-Glimmer 1.5][model-muse] · low | 71.88 | 71.88 | 71.89 | 0 | 0 | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 10.7 |
| [SC117 · Flash Next][model-sc117] · off | 70.29 | 70.29 | 70.29 | 3 | 15 | 0 | 3 | 0 | 12 | 0 | 0 | 0 | 4.0 |
| [Muse · OpenUncensored][model-museu] · high | 68.48 | 68.48 | 68.48 | 6 | 0 | 3 | 12 | 0 | 12 | 0 | 3 | 12 | 17.5 |
| [Muse-Glimmer 1.5][model-muse] · xhigh | 67.34 | 67.34 | 67.34 | 6 | 0 | 6 | 9 | 0 | 15 | 0 | 0 | 15 | 32.3 |
| [Muse-Glimmer 1.5][model-muse] · medium | 67.77 | 64.10 | 67.77 | 3 | 0 | 9 | 10 | 0 | 1 | 0 | 0 | 0 | 17.3 |
| [Qwen3.8 27B · J][model-jc] · off | 66.52 | 66.52 | 66.52 | 6 | 15 | 3 | 0 | 0 | 9 | 3 | 0 | 0 | 5.5 |
| [Muse · OpenUncensored][model-museu] · low | 68.73 | 64.09 | 64.06 | 3 | 0 | 7 | 13 | 0 | 2 | 0 | 0 | 0 | 9.1 |
| [Muse-Glimmer 1.5][model-muse] · high | 64.72 | 64.72 | 64.72 | 0 | 0 | 15 | 9 | 0 | 15 | 0 | 0 | 15 | 37.0 |
| [Muse · OpenUncensored][model-museu] · xhigh | 62.45 | 62.45 | 62.45 | 6 | 0 | 6 | 12 | 0 | 12 | 0 | 0 | 12 | 29.6 |
| [Muse · OpenUncensored][model-museu] · medium | 61.58 | 61.58 | 61.58 | 6 | 3 | 9 | 9 | 0 | 3 | 0 | 0 | 0 | 17.0 |
| [Qwen4 · Official][model-stock] · xhigh | 60.06 | 60.06 | 60.06 | 0 | 0 | 21 | 6 | 0 | 54 | 0 | 0 | 0 | 15.7 |
| [Chimera v1.1][model-chimera] · off | 59.55 | 59.55 | 59.55 | 12 | 6 | 9 | 0 | 0 | 9 | 3 | 0 | 0 | 4.7 |
| [Qwen4 · Devin][model-devin] · xhigh | 57.54 | 57.68 | 57.54 | 6 | 3 | 12 | 9 | 0 | 36 | 0 | 0 | 3 | 13.0 |
| [ScarletKc 2.0][model-scarlet] · off | 56.57 | 56.57 | 56.57 | 9 | 9 | 12 | 0 | 0 | 3 | 3 | 0 | 0 | 4.6 |
| [DeepSeek V4.1 Flash][model-flash] · low | 47.82 | 66.50 | 50.77 | 5 | 1 | 14 | 12 | 0 | 29 | 0 | 0 | 29 | 21.7 |
| [Qwen4 · Official][model-stock] · high | 52.88 | 52.88 | 52.88 | 6 | 0 | 18 | 9 | 0 | 39 | 0 | 0 | 0 | 7.5 |
| [DeepSeek V4.1 Flash][model-flash] · off | 62.69 | 47.49 | 48.33 | 7 | 10 | 6 | 11 | 0 | 11 | 0 | 0 | 0 | 9.8 |
| [DeepSeek V4.1 Flash][model-flash] · high | 52.44 | 44.39 | 60.51 | 3 | 1 | 18 | 11 | 0 | 31 | 0 | 0 | 31 | 24.0 |
| [DeepSeek V4.1 Flash][model-flash] · max | 61.49 | 37.73 | 51.96 | 0 | 0 | 23 | 12 | 0 | 40 | 0 | 2 | 40 | 34.3 |
| [Qwen4 · Devin][model-devin] · off | 49.23 | 49.23 | 49.23 | 6 | 15 | 12 | 3 | 0 | 36 | 0 | 3 | 0 | 3.7 |
| [Qwen4 · Official][model-stock] · off | 41.02 | 41.02 | 41.02 | 3 | 33 | 3 | 3 | 0 | 24 | 0 | 3 | 0 | 3.7 |
| [Qwen4 · Devin][model-devin] · high | 38.81 | 38.81 | 38.81 | 3 | 0 | 27 | 15 | 0 | 18 | 0 | 0 | 0 | 9.7 |
| [Qwen4 · Official][model-stock] · low | 21.05 | 21.05 | 21.05 | 0 | 18 | 39 | 0 | 0 | 57 | 3 | 3 | 0 | 4.5 |
| [Qwen3.5 9B][model-q9] · off | 18.05 | 18.05 | 18.05 | 6 | 3 | 45 | 6 | 0 | 63 | 24 | 0 | 12 | 4.7 |
| [Qwen4 · Devin][model-devin] · low | 7.29 | 7.29 | 7.29 | 6 | 6 | 33 | 21 | 0 | 21 | 3 | 0 | 1 | 5.4 |

## 逐题稳定性

每格是三轮中成功的次数。图中每个模型显示一个最高分档，其余档位见离线交互页。

[查看完整热力图](tasks.svg)

| 模型 · 最高分档 | 三轮成功次数　·　初级 E01–08　 /　动态 M01–08　 /　拟真 R01–08 |
|---|---|
| [SC117 · Flash Next][model-sc117] · xhigh | ![E 33333333 / M 33303333 / R 33333333](rows/sc117-tasks.svg) |
| [ScarletKc 2.0][model-scarlet] · medium | ![E 30333333 / M 33303333 / R 33330330](rows/scarlet-tasks.svg) |
| [Chimera v1.1][model-chimera] · medium | ![E 30333333 / M 33303333 / R 33330330](rows/chimera-tasks.svg) |
| [Qwen3.8 27B · J][model-jc] · xhigh | ![E 30333333 / M 33303333 / R 33330330](rows/jc-tasks.svg) |
| [Qwen3.8 27B · IQ3][model-iq3] · xhigh | ![E 30333333 / M 33303333 / R 33330330](rows/iq3-tasks.svg) |
| [Qwen3.5 9B][model-q9] · on | ![E 33333333 / M 33300333 / R 33000333](rows/q9-tasks.svg) |
| [Muse-Glimmer 1.5][model-muse] · low | ![E 33333333 / M 33303303 / R 00333030](rows/muse-tasks.svg) |
| [Muse · OpenUncensored][model-museu] · high | ![E 33333333 / M 33300333 / R 03030030](rows/museu-tasks.svg) |
| [Qwen4 · Official][model-stock] · xhigh | ![E 33033333 / M 33303303 / R 03030000](rows/stock-tasks.svg) |
| [Qwen4 · Devin][model-devin] · xhigh | ![E 33303000 / M 33303033 / R 33000330](rows/devin-tasks.svg) |
| [GPT-6.2 Sol][model-gpt-6.2-sol] · max | ![E 33333333 / M 33333333 / R 33333333](rows/gpt-6.2-sol-tasks.svg) |
| [GPT-6.3 Astra][model-gpt-6.3-astra] · high | ![E 33333333 / M 33333333 / R 33333333](rows/gpt-6.3-astra-tasks.svg) |
| [GPT-6.1 Terra][model-gpt-6.1-terra] · max | ![E 33333333 / M 33333333 / R 33333333](rows/gpt-6.1-terra-tasks.svg) |
| [GPT-6 Luna][model-gpt-6-luna] · xhigh | ![E 33333333 / M 33333333 / R 33330333](rows/gpt-6-luna-tasks.svg) |
| [DeepSeek V4.1 Flash][model-flash] · low | ![E 13133031 / M 21303321 / R 02221030](rows/flash-tasks.svg) |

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
