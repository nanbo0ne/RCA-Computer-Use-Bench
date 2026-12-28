"""Static GitHub-compatible scorecards generated exclusively from audited results."""

from html import escape

from .data import put
from .links import SOURCES, model_name

COLORS = {"8GB": "#097A73", "16GB": "#2567C9", "16GB+": "#6652B5", "在线": "#AF5A19", "特邀": "#3D677A"}
INK = "#142C42"
MUTED = "#4F677B"
LINE = "#DDE6EB"
PAPER = "#FFFFFF"
SLATE = "#F0F5F7"
HEAT = ("#F3D4CA", "#F4E7BC", "#ADDAD4", "#146F6A")


def value(n, suffix=""):
    return "—" if n is None else f"{n:.1f}" + suffix


class Sheet:
    def __init__(self, title, caption, height, width=1160):
        self.width = width
        self.height = height
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
            f"<title>{escape(title)}</title><desc>{escape(caption)}</desc>",
            '<style>text{font-family:"Segoe UI","Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}</style>',
        ]
        self.rect(1, 1, width - 2, height - 2, PAPER, 16, LINE)
        self.text(32, 42, title, 24, INK, 700)
        self.text(width - 32, 42, "R.C.A.    /    1.0", 17, "#14736D", 700, "end")
        self.text(32, 73, caption, 15, MUTED)

    def rect(self, x, y, w, h, color, radius=0, border="none"):
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="{radius}" fill="{color}" stroke="{border}"/>'
        )

    def text(self, x, y, text, size=16, color=INK, weight=400, anchor="start"):
        self.items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(text))}</text>'
        )

    def save(self, path):
        put(path, ("\n".join(self.items) + "\n</svg>\n").encode())

    def model(self, x, y, row, size):
        href = escape(SOURCES[row["key"]], quote=True)
        self.items.append(f'<a href="{href}" target="_blank" rel="noopener noreferrer">')
        self.text(x, y, row["short"], size, "#0969DA", 600)
        self.items.append("</a>")


def best(data, local=True):
    used = set()
    rows = []
    for row in data["seats"]:
        if (row["lane"] == "gpu") == local and row["key"] not in used:
            used.add(row["key"])
            rows.append(row)
    return rows


def scoreboard(rows, title, caption, out, show_speed=True):
    if not rows:
        return
    pitch = 68 if show_speed else 56
    sheet = Sheet(title, caption, len(rows) * pitch + 178)
    sheet.rect(21, 91, 1118, 37, SLATE, 8)
    columns = [
        (33, "组别"),
        (113, "模型"),
        (337, "思考档"),
        (455, "三轮加权分  /  100"),
        (838, "成功"),
        (942, "三轮全过"),
        (1050, "相对速度" if show_speed else "严重误操作"),
    ]
    for x, label in columns:
        sheet.text(x, 115, label, 15, MUTED, 600)
    for i, row in enumerate(rows):
        top = 128 + i * pitch
        y = top + (27 if show_speed else 34)
        color = COLORS[row["tier"]]
        tier = row["tier"] + ("*" if row["key"] in ("stock", "devin") else "")
        sheet.text(33, y, tier, 16, color, 700)
        sheet.model(113, y, row, 17)
        sheet.text(337, y, row["effort"], 15, MUTED)
        sheet.rect(455, y - 14, 292, 15, "#E9EFF3", 4)
        sheet.rect(455, y - 14, 2.92 * row["score"], 15, color, 4)
        sheet.text(808, y, f"{row['score']:.2f}", 17, color, 700, "end")
        sheet.text(838, y, f"{row['ok']} / 72", 16)
        sheet.text(942, y, f"{row['full']} / 24", 16)
        sheet.text(
            1123,
            y,
            value(row["speed_pct"], "%") if show_speed else row["forbidden"],
            16,
            INK,
            600,
            "end",
        )
        if show_speed:
            engine = row["engine"].split()[0]
            sheet.text(
                113,
                y + 23,
                f"{row['quant']}    ·    {engine}    ·    峰值 {row['gpu_gib']:.2f} GiB",
                13,
                MUTED,
            )
            sheet.text(
                455,
                y + 23,
                f"严重误操作 {row['forbidden']} 次    ·    单题中位耗时 {row['median_s']:.1f} 秒",
                13,
                MUTED,
            )
        sheet.rect(32, top + pitch - 1, 1096, 1, LINE)
    foot = (
        "速度仅比较本地解码。100% 为基准模型四档合并均速。"
        if show_speed
        else "在线服务与特邀子代理使用不同宿主。所有选手看到相同题面，按相同应用状态判分。"
    )
    if show_speed and any(r["key"] in ("stock", "devin") for r in rows):
        foot += "   * 带星号的两款模型按约定分组。请按实测峰值选卡，并预留桌面用量。"
    sheet.text(32, sheet.height - 16, foot, 14, MUTED)
    sheet.save(out)


def heatmap(rows, caption, out):
    if not rows:
        return
    sheet = Sheet("逐题稳定性   /   每格为三次中的成功次数", caption, 188 + len(rows) * 38)
    sheet.text(32, 117, "模型与思考档", 15, MUTED, 600)
    for col, name in enumerate(("初级控件  E", "动态交互  M", "拟真页面  R")):
        left = 326 + col * 270
        sheet.text(left, 101, name, 14, INK, 600)
        for n in range(8):
            sheet.text(left + 14 + 32 * n, 123, f"{n + 1:02}", 13, MUTED, 500, "middle")
    for i, row in enumerate(rows):
        y = 135 + i * 38
        sheet.model(32, y + 20, row, 15)
        sheet.text(304, y + 20, row["effort"], 14, MUTED, 400, "end")
        for j, v in enumerate(row["tasks"]):
            left = 326 + 270 * (j // 8) + 32 * (j % 8)
            sheet.rect(left, y, 28, 29, HEAT[v], 4)
            sheet.text(left + 14, y + 20, v, 15, PAPER if v == 3 else INK, 600, "middle")
    sheet.text(
        32,
        sheet.height - 21,
        "3 次都成功才算稳定通过。颜色反映完成次数，无法区分同样完成但步骤、错误数不同的选手。",
        14,
        MUTED,
    )
    sheet.save(out)


def row_graphics(row, folder):
    """GitHub flattens each image. Keep the model links in native table cells."""
    key, score = row["key"], row["score"]
    svg = '<svg xmlns="http://www.w3.org/2000/svg" role="img"'
    bar = (
        f'{svg} width="144" height="10" viewBox="0 0 144 10"><title>{score:.2f} / 100</title>'
        '<rect width="144" height="10" rx="4" fill="#DDE6EB"/>'
        f'<rect width="{score * 1.44:.2f}" height="10" rx="4" fill="{COLORS[row["tier"]]}"/>'
        '</svg>\n'
    )
    put(folder / f"{key}-score.svg", bar.encode())
    cells = [f'{svg} width="544" height="23" viewBox="0 0 544 23">']
    for n, count in enumerate(row["tasks"]):
        x = 21 * n + 20 * (n // 8)
        color = PAPER if count == 3 else INK
        cells.append(
            f'<rect x="{x}" width="19" height="23" rx="3" fill="{HEAT[count]}"/>'
            f'<text x="{x + 9.5}" y="16" text-anchor="middle" font-family="sans-serif" '
            f'font-size="13" fill="{color}">{count}</text>'
        )
    put(folder / f"{key}-tasks.svg", ("\n".join(cells) + "\n</svg>\n").encode())


def chart_table(data, chart, prefix=""):
    local, guests = best(data), best(data, False)
    if chart == "tasks":
        lines = [
            "| 模型 · 最高分档 | 三轮成功次数　·　初级 E01–08　 /　动态 M01–08　 /　拟真 R01–08 |",
            "|---|---|",
        ]
        for row in local + guests:
            runs = "".join(map(str, row["tasks"]))
            alt = f"E {runs[:8]} / M {runs[8:16]} / R {runs[16:]}"
            lines.append(
                f"| {model_name(row)} · {row['effort']} "
                f"| ![{alt}]({prefix}rows/{row['key']}-tasks.svg) |"
            )
        return lines

    gpu = chart == "local"
    lines = [
        "| 模型 · 思考档 | 综合分 / 100 | 成功 | 三轮全过 | 严重误操作 |"
        + (" 相对速度 |" if gpu else ""),
        "|---|---|---:|---:|---:|" + ("---:|" if gpu else ""),
    ]
    for r in local if gpu else guests:
        label = f"{model_name(r)} · {r['effort']}"
        if gpu:
            star = "＊" if r["key"] in ("stock", "devin") else ""
            engine = r["engine"].split()[0]
            label += f"<br>{r['tier']}{star} · {r['quant']} · {engine} · {r['gpu_gib']:.2f} GiB"
        score = f"**{r['score']:.2f}**<br>![得分条]({prefix}rows/{r['key']}-score.svg)"
        if gpu:
            score += f"<br>中位 {r['median_s']:.1f} 秒"
        lines.append(
            f"| {label} | {score} | {r['ok']}/72 | {r['full']}/24 | {r['forbidden']} |"
            + (f" {value(r['speed_pct'], '%')} |" if gpu else "")
        )
    return lines


def charts(data, out):
    local, guests = best(data), best(data, False)
    caption = (
        "全量三轮" if data["n"] == data["total"] else "阶段记录，仅含完整档位"
    ) + "   ·   每款模型展示分数最高的已测档位"
    scoreboard(local, "本地模型   /   单张 RTX PRO 6000 Blackwell", caption, out / "local.svg")
    scoreboard(guests, "在线与特邀选手   /   成功率与风险", caption, out / "guest.svg", False)
    heatmap(local + guests, caption, out / "tasks.svg")
    for row in local + guests:
        row_graphics(row, out / "rows")
