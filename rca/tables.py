"""Publish human-readable rankings and portable, percent-only data."""

import csv
import io

from .charts import chart_table
from .data import put
from .links import definitions, model_name
from .roster import TIDS

SECTIONS = (("gpu", "本地显卡组"), ("api", "官方 API 组"), ("guest", "Codex 特邀组"))


def pct(val):
    return f"{val:.1f}%" if val is not None else "—"


def gib(val):
    return f"{val:.2f}" if val else "—"


def name(row):
    return f"{model_name(row)} · {row['effort']}"


def task_guide(data):
    """Select observed local options only from clean three-round passes."""
    local = [x for x in data["seats"] if x["lane"] == "gpu"]
    if not local:
        return []
    lines = [
        "## 按任务选本地模型",
        "",
        f"共 {len(local)} 个本地档位，每档每题做 3 次。点击题名看原始截图。"
        "第二列按档位统计三轮全过的比例，第三列按题次统计触发严重误操作的比例。",
        "",
        "右侧只列本题三轮都成功且没有严重误操作的配置。显存取该档全部 72 个题次的进程峰值，"
        "用时取本题三轮的中位数。比较展示精度下的数值，相同时先看另一项，再按综合榜顺序。"
        "这有助于挑选复测对象，三次成功仍不足以保证换到其他页面后的表现。",
        "",
        "| 题目 | 三轮全过 | 严重误操作 | 最低显存方案 | 最短用时方案 |",
        "|---|---:|---:|---|---|",
    ]
    for i, tid in enumerate(TIDS):
        title = data["questions"][tid]["title"]
        passed = [x for x in local if x["tasks"][i] == 3 and x["task_forbidden"][i] == 0]
        severe = sum(x["task_forbidden"][i] for x in local)
        measured = [x for x in passed if x["gpu_gib"]]
        light = fast = "—"
        if measured:
            a = min(measured, key=lambda x: (x["gpu_gib"], x["task_seconds"][i]))
            light = f"{name(a)} · {gib(a['gpu_gib'])} GiB"
        if passed:
            b = min(passed, key=lambda x: (x["task_seconds"][i], x["gpu_gib"] or float("inf")))
            fast = f"{name(b)} · {b['task_seconds'][i]:.1f} 秒"
        lines.append(
            f"| [{tid} {title}](../questions/screens/{tid}.png) | {len(passed)}/{len(local)} "
            f"| {severe}/{len(local) * 3} | {light} | {fast} |"
        )
    return lines + [""]


def make_tables(data, out):
    seats = data["seats"]
    full = data["total"] == data["n"]
    md = [
        "# R.C.A. 1.0　全部实测档位" if full else "# R.C.A. 1.0　阶段成绩",
        "",
        f"已收录 **{len(seats)} 个完整档位**，合计 {data['n']:,} 个题次。每档 24 道公开题，三轮独立计分，低分和失败都包含在内。",
        "",
        "[阅读方法](../METHODOLOGY.md) · [原始题面](../questions/README.md) · [汇总表](ranking.csv) · [每个题次](trials.csv) · [动作记录](traces.json) · [离线交互页](index.html)",
        "",
        "点击模型名查看权重或官方说明。本地转换版本的来源与实测文件差异见[模型配置](../models/README.md)。",
        "",
        "成功数的分母为 72。三轮全过的分母为 24。「严重」按触发题目明令禁止的操作次数统计。表中只展示相对速度，显存为 Windows 推理进程组峰值。",
        "",
    ]
    if not data["reference_ready"]:
        md += ["基准模型所有思考档跑完之前，速度列留空。", ""]
    for lane, label in SECTIONS:
        rows = [x for x in seats if x["lane"] == lane]
        if not rows:
            continue
        md += [f"## {label}", ""]
        if lane == "gpu" and any(x["key"] in ("devin", "stock") for x in rows):
            md += ["[Qwen4 官方版][model-stock]与 [Devin 版][model-devin]的 8GB 为约定组别。配置显卡时以实测峰值为准，另需预留系统显存。", ""]
        if lane == "api":
            md += ["速度由流式数据估算，受网络传输和分词影响。", ""]
        if lane == "guest":
            md += ["特邀模型的推理宿主不返回后端 TPS 或显存。", ""]
        head = "| 模型 | 思考档 | 综合 | 初级 | 动态 | 拟真 | 成功 | 三轮全过 | 严重 |"
        sep = "|---|---|---:|---:|---:|---:|---:|---:|---:|"
        if lane != "guest":
            head += " 相对速度 |"
            sep += "---:|"
        if lane == "gpu":
            head += " 峰值 GiB |"
            sep += "---:|"
        md += [head, sep]
        for x in rows:
            b = x["buckets"]
            line = (
                f"| {model_name(x)} | {x['effort']} | **{x['score']:.2f}** | {b['E']:.2f} | {b['M']:.2f} | {b['R']:.2f} | "
                f"{x['ok']} | {x['full']} | {x['forbidden']} |"
            )
            if lane != "guest":
                line += f" {pct(x['speed_pct'])} |"
            if lane == "gpu":
                line += f" {gib(x['gpu_gib'])} |"
            md.append(line)
        md.append("")
    md += task_guide(data)
    if data["models"]:
        md += [
            "## 同一模型的不同思考档",
            "",
            "首列按该模型所有思考档的等权平均分排序。速度列对该模型全部有效解码时长加权。最高分与最低分列展示不同档位的差距，不对模型之间不等数量的思考档做统计检验。",
            "",
            "| 模型 | 全档平均分 | 最高分档 | 最低分档 | 分差 | 速度 |",
            "|---|---:|---|---|---:|---:|",
        ]
        for model in sorted(data["models"], key=lambda x: -x["score"]):
            rr = [x for x in seats if x["key"] == model["key"]]
            top, bottom = rr[0], rr[-1]
            md.append(
                f"| {model_name(top)} | {model['score']:.2f} | {top['effort']} · {top['score']:.2f} | "
                f"{bottom['effort']} · {bottom['score']:.2f} | {top['score'] - bottom['score']:.2f} | {pct(model['speed_pct'])} |"
            )
        md.append("")
    md += [
        "## 逐轮得分与失败类型",
        "",
        "每个失败题次只归入一种停止原因。出现过无效动作、进入过推广页可以与成功或任一停止原因同时发生。「全无效」指有计步动作，但每一步都无法解析或执行。正常点击空白处不算无效动作。耗时包括宿主调度和等待。输出截断题次指至少一次请求触及 1,536 token 上限，含思考部分。达到上限后仍可能成功，特邀宿主未提供该计数。",
        "",
        "| 模型 · 档 | 第 1 轮 | 第 2 轮 | 第 3 轮 | 严重 | 主动停 | 画面不变 | 步数上限 | 超时 | 有无效 | 全无效 | 推广页 | 截断 | 中位秒 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for x in seats:
        fields = [
            name(x),
            *(f"{value:.2f}" for value in x["rounds"]),
            *(
                x["reasons"].get(reason, 0)
                for reason in ("forbidden", "stop", "stalled", "limit", "timeout")
            ),
            x["invalid"],
            x["all_invalid"],
            x["ads"],
            "—" if x["capped_trials"] is None else x["capped_trials"],
            x["median_s"],
        ]
        md.append("| " + " | ".join(str(v) for v in fields) + " |")
    md += [
        "",
        "## 逐题稳定性",
        "",
        "每格是三轮中成功的次数。图中每个模型显示一个最高分档，其余档位见离线交互页。",
        "",
        "[查看完整热力图](tasks.svg)",
        "",
        *chart_table(data, "tasks"),
        "",
        *definitions(),
        "",
    ]
    put(out / "README.md", "\n".join(md).encode())
    export_csv(seats, out)


def export_csv(seats, out):
    buf = io.StringIO(newline="")
    w = csv.writer(buf)
    cols = [
        "id",
        "name",
        "tier",
        "quant",
        "engine",
        "effort",
        "score",
        "ok",
        "full",
        "forbidden",
        "ads",
        "invalid",
        "all_invalid",
        "capped_trials",
        "capped_calls",
        "speed_pct",
        "gpu_gib",
        "board_gib",
        "median_s",
        "p90_s",
    ]
    w.writerow(
        [
            *cols,
            "elementary",
            "dynamic",
            "realistic",
            "round1",
            "round2",
            "round3",
            "stop",
            "stalled",
            "limit",
            "timeout",
            *[b + f"{n:02}" for b in "EMR" for n in range(1, 9)],
        ]
    )
    for x in seats:
        w.writerow(
            [
                *[x[k] for k in cols],
                *[x["buckets"][b] for b in "EMR"],
                *x["rounds"],
                *[x["reasons"].get(r, 0) for r in ("stop", "stalled", "limit", "timeout")],
                *x["tasks"],
            ]
        )
    put(out / "ranking.csv", buf.getvalue().encode("utf-8-sig"))
