"""Static GitHub-compatible scorecards generated exclusively from audited results."""

from html import escape

from .data import put
from .report import COLORS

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
        sheet.text(113, y, row["short"], 17, INK, 600)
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
        "速度仅比较本地解码。100% 为 JonathanColetti Qwen3.8 27B 四档合并均速。"
        if show_speed
        else "在线服务与特邀子代理使用不同宿主。所有选手看到相同题面，按相同应用状态判分。"
    )
    if show_speed and any(r["key"] in ("stock", "devin") for r in rows):
        foot += "   * Qwen4 按约定分组。请按实测峰值选卡，并预留桌面用量。"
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
        sheet.text(32, y + 20, row["short"], 15, INK, 600)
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


def charts(data, out):
    local, guests = best(data), best(data, False)
    caption = (
        "全量三轮" if data["n"] == data["total"] else "阶段记录，仅含完整档位"
    ) + "   ·   每款模型展示分数最高的已测档位"
    scoreboard(local, "本地模型   /   单张 RTX PRO 6000 Blackwell", caption, out / "local.svg")
    scoreboard(guests, "在线与特邀选手   /   成功率与风险", caption, out / "guest.svg", False)
    heatmap(local + guests, caption, out / "tasks.svg")
