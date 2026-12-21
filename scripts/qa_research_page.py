"""Headless Chromium QA for the static research page."""

from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp" / "qa"
OUTPUT.mkdir(parents=True, exist_ok=True)
PORT = 8768
URL = f"http://127.0.0.1:{PORT}/site/legacy-v1.html"


def wait_for(url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if 200 <= response.status < 300:
                    return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError(f"Timed out waiting for {url}")


def main() -> None:
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    reports = []
    browser_errors: list[str] = []
    try:
        wait_for(URL)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                channel="chrome",
                headless=True,
            )
            for name, width, height in (
                ("desktop", 1440, 1000),
                ("laptop", 1024, 900),
                ("tablet", 768, 900),
                ("mobile-large", 390, 844),
                ("mobile-small", 375, 812),
                ("mobile-landscape", 812, 375),
            ):
                page = browser.new_page(viewport={"width": width, "height": height})
                page.on("pageerror", lambda error: browser_errors.append(str(error)))
                page.on(
                    "console",
                    lambda message: browser_errors.append(message.text)
                    if message.type == "error"
                    else None,
                )
                page.goto(URL, wait_until="networkidle")
                metrics = page.evaluate(
                    """() => {
                      const ids = new Set([...document.querySelectorAll('[id]')].map(n => n.id));
                      return {
                        title: document.title,
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                        brokenAnchors: [...document.querySelectorAll('a[href^="#"]')]
                          .filter(a => a.hash && !ids.has(a.hash.slice(1)))
                          .map(a => a.getAttribute('href')),
                        h1Count: document.querySelectorAll('h1').length,
                        sectionCount: document.querySelectorAll('main section').length,
                        monthButtons: document.querySelectorAll('.month-btn').length,
                        monthlyRows: document.querySelectorAll('#monthlyTable tr').length,
                        chartPaths: document.querySelectorAll('#navChart path').length,
                        attributionRows: document.querySelectorAll('#attributionBars .attrib-row').length,
                        minTouchHeight: Math.min(...[...document.querySelectorAll('.month-btn, .nav a, summary')]
                          .map(node => node.getBoundingClientRect().height)),
                        dataReady: Boolean(window.DSL_DATA),
                        text: document.body.innerText,
                      };
                    }"""
                )
                if metrics["scrollWidth"] > metrics["clientWidth"] + 1:
                    raise AssertionError(
                        f"{name}: horizontal overflow "
                        f"{metrics['scrollWidth']} > {metrics['clientWidth']}"
                    )
                if metrics["brokenAnchors"]:
                    raise AssertionError(f"{name}: broken anchors {metrics['brokenAnchors']}")
                if metrics["h1Count"] != 1 or metrics["sectionCount"] != 9:
                    raise AssertionError(
                        f"{name}: expected one h1 and nine sections, got "
                        f"{metrics['h1Count']}/{metrics['sectionCount']}"
                    )
                if metrics["minTouchHeight"] < 43.5:
                    raise AssertionError(
                        f"{name}: touch target below 44px ({metrics['minTouchHeight']})"
                    )
                if not (
                    metrics["dataReady"]
                    and metrics["monthButtons"] == 9
                    and metrics["monthlyRows"] == 13
                    and metrics["chartPaths"] == 2
                    and metrics["attributionRows"] == 4
                ):
                    raise AssertionError(f"{name}: interactive content incomplete")
                for phrase in (
                    "24 / 80",
                    "10.40% → 10.48%",
                    "不是独立人工 gold",
                    "Paper research",
                ):
                    if phrase not in metrics["text"]:
                        raise AssertionError(f"{name}: missing disclosure {phrase}")

                if name == "desktop":
                    page.locator('.month-btn[data-month="2026-01-31"]').click()
                    pressed = page.locator(
                        '.month-btn[data-month="2026-01-31"]'
                    ).get_attribute("aria-pressed")
                    detail = page.locator("#overlayDetail").inner_text()
                    if pressed != "true" or "IEF" not in detail or "+2.00%" not in detail:
                        raise AssertionError("January overlay interaction failed")
                    page.emulate_media(reduced_motion="reduce")
                    if not page.evaluate(
                        "matchMedia('(prefers-reduced-motion: reduce)').matches"
                    ):
                        raise AssertionError("reduced-motion emulation failed")

                screenshot_path = OUTPUT / f"{name}.png"
                page.screenshot(
                    path=str(screenshot_path),
                    full_page=False,
                )
                if name in {"desktop", "mobile-small"}:
                    page.screenshot(
                        path=str(OUTPUT / f"{name}-full.png"),
                        full_page=True,
                    )
                with Image.open(screenshot_path) as screenshot:
                    screenshot_extrema = screenshot.convert("RGB").getextrema()
                    non_blank = any(low != high for low, high in screenshot_extrema)
                    if screenshot.size != (width, height) or not non_blank:
                        raise AssertionError(f"{name}: blank or malformed screenshot")
                    screenshot_size = list(screenshot.size)
                reports.append(
                    {
                        "viewport": name,
                        "width": width,
                        "height": height,
                        "scrollWidth": metrics["scrollWidth"],
                        "clientWidth": metrics["clientWidth"],
                        "monthButtons": metrics["monthButtons"],
                        "monthlyRows": metrics["monthlyRows"],
                        "chartPaths": metrics["chartPaths"],
                        "attributionRows": metrics["attributionRows"],
                        "minTouchHeight": metrics["minTouchHeight"],
                        "screenshot": screenshot_size,
                        "nonBlank": non_blank,
                    }
                )
                page.close()
            browser.close()
    finally:
        server.terminate()
        try:
            server.wait(timeout=3)
        except subprocess.TimeoutExpired:
            server.kill()
    if browser_errors:
        raise AssertionError(f"Browser errors: {browser_errors}")
    payload = {"status": "pass", "reports": reports}
    (ROOT / "reports" / "day14_browser_qa.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
