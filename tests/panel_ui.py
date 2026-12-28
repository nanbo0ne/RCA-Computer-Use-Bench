"""Exercise the polling dashboard with an isolated in-memory status feed."""

import os

from playwright.sync_api import expect, sync_playwright

from rca.links import SOURCES, linked_template
from rca.roster import ROOT


def feed():
    metrics = dict(n=9, delta=7168, peak=10240, tps=32.5, score=75.6, ok=7, elapsed=12.0)
    row = dict(
        id="q9",
        name="Qwen3.5-9B",
        tier="8GB",
        lane="gpu",
        engine="Test",
        quant="Q4",
        total=72,
        efforts=[dict(name="on", eta=756, **metrics)],
        **metrics,
    )
    worker = dict(
        worker="local",
        key="q9",
        phase="run",
        done=False,
        ts=100,
        started=80,
        effort="on",
        tps=39.5,
        gpu=9216,
        frame=100,
        stage="测试输入",
        tid="E01",
        rd=1,
        step=3,
    )
    return dict(rows=[row], workers=[worker], n=9, total=72, flags=[], now=100)


def main():
    state = feed()
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(
            channel=os.getenv("RCA_BROWSER", "msedge") or None,
            headless=True,
            args=["--disable-gpu", "--disable-background-networking"],
        )
        ctx = b.new_context(
            locale="zh-CN", service_workers="block", viewport={"width": 1250, "height": 900}
        )

        def local(route):
            url = route.request.url.split("?", 1)[0]
            if url == "http://test.invalid/":
                route.fulfill(
                    body=linked_template("panel.html"), content_type="text/html; charset=utf-8"
                )
            elif url == "http://test.invalid/status":
                route.fulfill(json=state)
            elif url == "http://test.invalid/frame/local":
                route.fulfill(path=str(ROOT / "questions/screens/E01.png"), content_type="image/png")
            else:
                route.abort()

        ctx.route("**/*", local)
        pg = ctx.new_page()
        pg.on("pageerror", lambda exc: errors.append(str(exc)))
        pg.set_default_timeout(5000)
        pg.goto("http://test.invalid/")
        expect(pg.locator("#led")).to_have_text("实时连接")
        expect(pg.locator("#pct")).to_have_text("12.50%")
        expect(pg.locator("#numbers")).to_contain_text("39.5")
        expect(pg.locator("#live")).to_contain_text("测试输入")
        expect(pg.locator("#live h3 a")).to_have_attribute("href", SOURCES["q9"])
        expect(pg.locator("#list .name a")).to_have_attribute("href", SOURCES["q9"])
        with pg.expect_popup() as popup:
            pg.locator("#list .name a").click()
        popup.value.close()
        expect(pg.locator("#list tbody")).not_to_be_visible()
        pg.locator("#live img").click()
        expect(pg.locator("#zoom")).to_be_visible()
        pg.locator("#dismiss").click()
        pg.locator("#list summary").click()
        expect(pg.locator("#list tbody")).to_contain_text("7.0 GiB")
        expect(pg.locator("#list tbody")).to_contain_text("10.0 GiB")
        state["n"] = 72
        state["rows"][0].update(n=72)
        state["rows"][0]["efforts"][0].update(n=72, eta=0)
        state["workers"][0]["done"] = True
        expect(pg.locator("#pct")).to_have_text("100.00%")
        expect(pg.locator("#numbers")).not_to_contain_text("39.5")
        expect(pg.locator("#list tbody")).to_be_visible()
        expect(pg.locator("#live")).to_contain_text("所有轮次已完成")
        pg.set_viewport_size({"width": 390, "height": 850})
        assert pg.evaluate("document.body.scrollWidth<=innerWidth")
        pg.locator("#tabs").get_by_text("特邀").click()
        assert pg.locator("#list details").count() == 0
        assert not errors, errors
        b.close()
    print("Passed progress, preview, ETA table, responsive layout and completion checks.")


if __name__ == "__main__":
    main()
