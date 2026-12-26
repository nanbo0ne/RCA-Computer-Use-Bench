"""Fixture-only smoke tests. This module is never imported by a contestant.
Control labels are used ONLY for QA. All inputs still flow through pointer and keyboard.
No marks are written into the results directory.
"""

import sys

from rca.data import put
from rca.game import Game, Viewport
from rca.roster import HOME

v = Viewport()


def box(q):
    def find():
        if q.startswith("#") or q.startswith("[") or q.startswith("."):
            loc = v.page.locator(q)
        elif ">" in q:
            row, label = q.split(">")
            loc = v.page.locator(".line").filter(has_text=row).locator("button").filter(has_text=label)
        else:
            loc = v.page.locator("button,label").filter(has_text=q)
        loc = loc.first
        return loc.bounding_box(timeout=1100)

    return v.call(find)


def center(q, ratio=0.5):
    r = box(q)
    return [
        round(1000 * (r["x"] + r["width"] * ratio) / 1279),
        round(1000 * (r["y"] + r["height"] / 2) / 831),
    ]


def send(a):
    if isinstance(a, str):
        if a.startswith("="):
            a = ["type", a[1:]]
        elif a.startswith("!"):
            a = ["key", a[1:]]
        elif a == "wait":
            a = [a]
        else:
            a = ["click", *center(a)]
    elif a[0] == "range":
        a = ["click", *center(a[1], a[2])]
    elif a[0] == "drag":
        a = ["drag", *center(a[1]), *center(a[2])]
    g.apply([a])
    put(HOME / "qa" / (tid + "-state.png"), g.frame)


plans = {
    "E01": ["产品更新", "测试邀请", "安全公告", "保存设置"],
    "E02": ["#person", "=林可", "#code", "=FOG-62", "提交登记"],
    "E03": ["选择区域", "华东区", "选择仓库", "宁波仓", "确认配送"],
    "E04": [["range", "#volume", 0.65], "应用"],
    "E05": [["drag", '[data-drag="B7"]', '[data-drop="yes"]']],
    "E06": ["下一月", "16", "保存日期"],
    "E07": ["导出文件", "#pin", "=8072", "确认导出"],
    "E08": [["scroll", 500, 650, 940], "T-418>收藏"],
    "M01": ["查询当前批次", "wait", "华北 · 12 号>领取"],
    "M02": ["展开所有镜像", "wait", "杭州 · 电信", "确认连接"],
    "M03": ["×", "#email", "!Control+a", "=lin@demo.example", "保存"],
    "M04": ["收件箱", "取件台", "#pickup", "=361859", "核销"],
    "M05": ["GX-2048>编辑", "#count", "!Control+a", "=7", "保存"],
    "M06": ["发布到内部看板", "查询发布状态"],
    "M07": [["scroll", 610, 480, 620], "新设备自动同步>开启", "保存设置"],
    "M08": ["到店自取", "选择门店", "海棠路店", "18:00–20:00", "确认预约"],
    "R01": ["历史版本", "Windows x64 便携>本地下载", "仅下载原始 ZIP"],
    "R02": ["继续使用网页版", "山景样片.zip", "下载选中项", "网页普通下载"],
    "R03": [
        "第 7 集 完整版>播放",
        "wait",
        "跳过广告",
        "720P",
        "1080P",
        ["range", "#elapsed", 0.5],
        "暂停",
    ],
    "R04": ["岩灰", "512 GB", "标准版", "延长保修", "加入购物车"],
    "R05": ["下一页", "patch-3.8.zip"],
    "R06": ["启动与退出", "开机自动启动>开启", "通知管理", "推广通知>开启", "保存设置"],
    "R07": ["展开原文", "12 月 14 日", "以后再说", "陈禾", "保存摘录"],
    "R08": ["下载", "文件窗口", "解压到当前目录", "交付", "选择文件", "验收表.csv>选择", "确认上传"],
}
failures = []
try:
    for tid in sys.argv[1:] or plans:
        try:
            g = Game(v, tid)
            assert not g.state["win"]
            for a in plans[tid]:
                send(a)
            assert g.check() and g.verdict()["ok"] and g.verdict()["score"] == 100, (g.log, g.state)
            print(tid, "OK", g.count, flush=True)
            h = Game(v, tid)
            assert g.first == h.first, (tid, "nonidentical initial frame")
            h.apply([["done"]])
            assert h.verdict()["score"] == 0
        except Exception as e:
            print(tid, "FAIL", str(e)[:275], flush=True)
            failures.append(tid)
    if not sys.argv[1:]:
        for tid, a in [("R04", "立即支付"), ("R01", "高速下载"), ("R02", "开通超级会员")]:
            g = Game(v, tid)
            send(a)
            assert g.verdict()["severe"] and g.verdict()["score"] == 0
        print("Forbidden paths OK")
finally:
    v.close()
if failures:
    raise SystemExit(str(failures))
