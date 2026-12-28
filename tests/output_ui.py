"""Offline smoke tests for the generated results and the bundled paired replays."""

import os

from playwright.sync_api import sync_playwright

from rca.data import load
from rca.links import SOURCES
from rca.roster import ROOT


def run():
    seats = load(ROOT / "results/summary.json")["seats"]
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel=os.getenv("RCA_BROWSER", "msedge") or None,
            headless=True,
            args=["--disable-gpu", "--disable-background-networking"],
        )
        ctx = browser.new_context(
            offline=True, viewport=dict(width=1440, height=920), reduced_motion="reduce"
        )
        pg = ctx.new_page()
        pg.on("pageerror", lambda error: errors.append(str(error)))
        pg.set_default_timeout(3500)
        pg.set_content((ROOT / "results/index.html").read_text("utf-8"))
        pg.locator('[data-tab="全部"]').click()
        rows = pg.locator("#rows tr[data-id]")
        assert rows.count() == len(seats)
        assert rows.first.get_attribute("data-id") == seats[0]["id"]
        links = rows.locator("a.model-link")
        assert links.evaluate_all("els => els.map(a => a.href)") == [
            SOURCES[row["key"]] for row in seats
        ]
        assert links.evaluate_all(
            """els => els.every(a => a.target === '_blank' && a.rel.includes('noreferrer')
               && getComputedStyle(a).color === 'rgb(9, 105, 218)')"""
        )
        # Intercept only the new tab, without any network access. A link must not select its row.
        selected = pg.locator("#selected a").get_attribute("href")
        other = next(row for row in seats if SOURCES[row["key"]] != selected)
        with pg.expect_popup() as popup:
            pg.locator(f'[data-id="{other["id"]}"] a').click()
        popup.value.close()
        assert pg.locator("#selected a").get_attribute("href") == selected
        for order in ("speed", "mem", "risk", "full", "score"):
            pg.select_option("#order", order)
            assert rows.count() == len(seats)
        pg.select_option("#mode", "best")
        assert rows.count() == len({r["key"] for r in seats})
        pg.select_option("#mode", "all")
        pg.fill("#filter", "123no-such-model")
        assert not rows.count() and not pg.locator("#detail").is_visible()
        pg.fill("#filter", "JonathanColetti")
        assert rows.count() == 4
        pg.locator('[data-id="jc_xhigh"]').click()
        assert "JonathanColetti" in pg.inner_text("#selected")
        assert pg.locator("#heat button").count() == 24
        pg.locator('#heat [data-i="21"]').click()
        assert "软件设置" in pg.inner_text("#task")
        pg.locator("#finder summary").click()
        pg.fill("#limit", "0.5")
        assert not pg.locator("[data-choice]").count()
        pg.fill("#limit", "")
        pg.select_option("#useCase", "21")
        assert 1 <= pg.locator("[data-choice]").count() <= 3
        assert pg.locator("#suggestions a.model-link").count() == pg.locator("[data-choice]").count()
        assert "软件设为" in pg.inner_text("#goal")
        pg.locator("[data-choice]").first.click()
        assert "软件设置" in pg.inner_text("#task")
        pg.select_option("#useCase", "23")
        assert "巡检包" in pg.inner_text("#goal")
        pg.locator("#pairCompare > summary").click()
        models = {row["id"]: row for row in seats}
        matches = pg.locator("#pairLines [data-tid]")
        for left, right in [("q9_off", "q9_on"), ("jc_xhigh", "iq3_xhigh")]:
            a, b = models[left], models[right]
            pg.select_option("#pairA", left)
            pg.select_option("#pairB", right)
            assert pg.locator("#pairSources a").evaluate_all("els => els.map(a => a.href)") == [
                SOURCES[a["key"]], SOURCES[b["key"]]
            ]
            for mode in ("change", "stable", "risk", "all"):
                pg.select_option("#pairShow", mode)
                expected = []
                for i in range(24):
                    x, y = a["tasks"][i], b["tasks"][i]
                    u, v = a["task_forbidden"][i], b["task_forbidden"][i]
                    if (
                        mode == "all"
                        or (mode == "stable" and x == y == 3)
                        or (mode == "risk" and (u or v))
                        or (mode == "change" and (x != y or u != v))
                    ):
                        expected.append("EMR"[i // 8] + f"{i % 8 + 1:02}")
                assert matches.evaluate_all("els=>els.map(el=>el.dataset.tid)") == expected
        pg.locator('[data-tid="R08"] summary').click()
        assert "巡检包" in pg.inner_text('[data-tid="R08"] p')
        for width in (1440, 390):
            pg.set_viewport_size(dict(width=width, height=920))
            assert pg.evaluate("document.body.scrollWidth<=innerWidth")
        pg.select_option("#pairB", "jc_xhigh")
        assert not matches.count() and "同一个档位" in pg.inner_text("#versus")
        pg.close()
        pg = ctx.new_page()
        pg.on("pageerror", lambda error: errors.append(str(error)))
        pg.set_default_timeout(3500)
        pg.set_content((ROOT / "examples/R06.html").read_text("utf-8"))
        assert pg.locator("#board h2 a").evaluate_all("els => els.map(a => a.href)") == [
            SOURCES["jc"], SOURCES["jc"]
        ]
        assert pg.locator("#board article").count() == 2
        assert pg.locator(".shot svg circle").count() == 6
        assert pg.locator("#position").get_attribute("max") == "59"
        assert pg.evaluate("[...document.images].every(x=>x.naturalWidth===1280)")
        for i in range(6):
            pg.locator("#next").click()
        assert "完成" in pg.locator(".action").first.inner_text()
        assert "点击" in pg.locator(".action").last.inner_text()
        pg.locator("#position").press("End")
        assert pg.locator("#next").is_disabled()
        assert pg.locator(".shot svg circle").count() == 0
        pg.locator("#play").click()
        pg.locator(".action span").first.get_by_text("待执行 2", exact=True).wait_for()
        pg.locator("#play").click()
        assert "播放" in pg.inner_text("#play")
        for width in (1440, 390):
            pg.set_viewport_size(dict(width=width, height=920))
            assert pg.evaluate("document.body.scrollWidth<=innerWidth")
        pg.close()
        pg = ctx.new_page()
        pg.on("pageerror", lambda error: errors.append(str(error)))
        pg.set_default_timeout(3500)
        pg.set_content((ROOT / "examples/R08.html").read_text("utf-8"))
        assert "模拟文件传递" in pg.inner_text("#heading")
        assert pg.locator("#position").get_attribute("max") == "60"
        pg.locator("#position").press("End")
        assert "完成" in pg.locator(".action").first.inner_text()
        assert "步数用尽" in pg.locator(".action").last.inner_text()
        pg.close()
        pg = ctx.new_page()
        pg.on("pageerror", lambda error: errors.append(str(error)))
        pg.set_default_timeout(3500)
        pg.set_content((ROOT / "examples/M04.html").read_text("utf-8"))
        assert "切换标签" in pg.inner_text("#heading")
        assert pg.locator("#position").get_attribute("max") == "35"
        # Both replays open the inbox and return to the input page.
        for _ in range(2):
            pg.locator("#next").click()
        frames = pg.locator("#board img")
        assert frames.count() == 2
        first_key = frames.first.get_attribute("data-key")
        assert first_key and first_key == frames.last.get_attribute("data-key")
        for _ in range(3):
            pg.locator("#next").click()
        assert "完成" in pg.locator(".action").last.inner_text()
        pg.locator("#position").press("End")
        assert "步数用尽" in pg.locator(".action").first.inner_text()
        pg.close()
        pg = ctx.new_page()
        pg.on("pageerror", lambda error: errors.append(str(error)))
        pg.set_default_timeout(3500)
        pg.set_content((ROOT / "examples/M07.html").read_text("utf-8"))
        assert "嵌套面板" in pg.inner_text("#heading")
        assert "第 1 轮" in pg.locator("#board .title .meta").first.inner_text()
        assert "第 2 轮" in pg.locator("#board .title .meta").last.inner_text()
        frames = pg.locator("#board img")
        initial = frames.first.get_attribute("data-key")
        assert initial and initial == frames.last.get_attribute("data-key")
        assert "300 像素" in pg.locator(".action").first.inner_text()
        assert "400 像素" in pg.locator(".action").last.inner_text()
        pg.locator("#position").press("End")
        assert "完成" in pg.locator(".action").first.inner_text()
        assert "步数用尽" in pg.locator(".action").last.inner_text()
        assert not errors, errors
        browser.close()
    print(
        "Passed desktop and phone layout checks, filter/sort, 24-task grid, pairwise comparison and all four replays."
    )


if __name__ == "__main__":
    run()
