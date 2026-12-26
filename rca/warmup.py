"""Unscored calibration. Check that each selected setting accepts a real image."""

import os
import time

from playwright.sync_api import sync_playwright

from .data import live, put
from .roster import MODELS
from .run import setup


def calibration():
    # Deliberately unrelated to the 24 tasks. A wrong answer does not exclude a model.
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=os.getenv("RCA_BROWSER", "msedge") or None,
            headless=True,
            args=["--disable-gpu", "--disable-background-networking"],
        )
        try:
            pg = browser.new_page(viewport={"width": 1280, "height": 832}, offline=True)
            pg.set_content("""
                <body style="background:#f1f4f6">
                <button style="position:absolute;left:826px;top:405px;width:180px;height:68px;
                border-radius:10px;font:26px Arial;color:white;background:#2153dc">RAVEN 729</button>
                <button style="position:absolute;left:146px;top:160px;width:200px;
                height:48px;font:22px Arial">OCEAN 153</button>""")
            return pg.screenshot()
        finally:
            browser.close()


def visual_probe(backend, directory):
    image = calibration()
    key = backend.key
    results = {}
    for effort in MODELS[key]["efforts"]:
        live("local", phase="loading", stage="非计分视觉检查 · " + effort, effort=effort)
        req = setup(key, effort, "点击蓝色按钮。只返回动作数组。", image, backend.alias)
        req["max_tokens"] = 384
        output, metrics = backend.infer(req, lambda rate: None, time.time() + 240)
        results[effort] = dict(
            finish=metrics["finish"],
            input_tokens=metrics.get("input_tokens"),
            emitted_action="click" in output,
            returned_text=bool(output),
        )
        put(directory / "check.json", results)
        print("Unscored image request", key, effort, results[effort], flush=True)
