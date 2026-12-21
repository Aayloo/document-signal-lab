"""Desktop/mobile browser QA for the v1.1 product shell."""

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
OUTPUT = ROOT / "tmp" / "qa-v11"
OUTPUT.mkdir(parents=True, exist_ok=True)
PORT = 8771
URL = f"http://127.0.0.1:{PORT}/site/"
ROUTES = (
    "overview",
    "documents",
    "evidence",
    "signals",
    "overlay",
    "backtest",
    "audit",
)


def wait_for(url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if 200 <= response.status < 300:
                    return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError("Timed out waiting for product shell server.")


def main() -> None:
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    errors = []
    reports = []
    try:
        wait_for(URL)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            for name, width, height in (
                ("desktop", 1440, 1000),
                ("laptop", 1024, 900),
                ("tablet", 768, 900),
                ("mobile-large", 390, 844),
                ("mobile-small", 375, 812),
                ("mobile-landscape", 812, 375),
            ):
                page = browser.new_page(viewport={"width": width, "height": height})
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on(
                    "console",
                    lambda message: errors.append(message.text)
                    if message.type == "error"
                    else None,
                )
                page.goto(f"{URL}#/overview", wait_until="networkidle")
                metrics = page.evaluate(
                    """() => {
                      const visible = nodes => [...nodes].filter(node => {
                        const rect = node.getBoundingClientRect();
                        const style = getComputedStyle(node);
                        return rect.width > 1 && rect.height > 1 && style.visibility !== 'hidden';
                      });
                      const interactive = visible(document.querySelectorAll(
                        '.nav-link,.btn,.workspace-card,.artifact-link,.brand'
                      ));
                      return {
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                        h1Count: document.querySelectorAll('h1').length,
                        navLinks: document.querySelectorAll('.nav-link').length,
                        views: document.querySelectorAll('.view').length,
                        visibleViews: visible(document.querySelectorAll('.view')).length,
                        monthMetric: document.querySelector('.metric strong')?.textContent.trim(),
                        minTouchHeight: Math.min(...interactive.map(node => node.getBoundingClientRect().height)),
                        menuVisible: visible(document.querySelectorAll('#mobileMenu')).length === 1,
                        railInert: document.querySelector('#workspaceRail').inert,
                        legacyHref: document.querySelector('.legacy')?.getAttribute('href'),
                      };
                    }"""
                )
                if metrics["scrollWidth"] > metrics["clientWidth"] + 1:
                    raise AssertionError(f"{name}: horizontal overflow")
                if metrics["h1Count"] != 1 or metrics["navLinks"] != 7 or metrics["views"] != 7:
                    raise AssertionError(f"{name}: shell structure incomplete")
                if metrics["visibleViews"] != 1 or metrics["minTouchHeight"] < 43.5:
                    raise AssertionError(
                        f"{name}: route visibility/touch target failed {metrics}"
                    )
                if metrics["legacyHref"] != "legacy-v1.html":
                    raise AssertionError(f"{name}: legacy report link missing")

                if name == "desktop":
                    visited = []
                    for route in ROUTES:
                        page.locator(f'.nav-link[data-route="{route}"]').click()
                        page.wait_for_timeout(30)
                        visited.append(
                            page.evaluate(
                                """route => ({
                                  hash: location.hash,
                                  title: document.querySelector('#workspaceTitle').textContent.trim(),
                                  current: document.querySelector('.nav-link[aria-current="page"]')?.dataset.route,
                                  inspector: document.querySelector('#inspectorRoute').textContent.trim(),
                                  visible: [...document.querySelectorAll('.view')]
                                    .filter(node => !node.hidden).map(node => node.id),
                                })""",
                                route,
                            )
                        )
                    for route, item in zip(ROUTES, visited):
                        if (
                            item["hash"] != f"#/{route}"
                            or item["current"] != route
                            or item["inspector"] != f"#/{route}"
                            or item["visible"] != [f"view-{route}"]
                        ):
                            raise AssertionError(f"route interaction failed: {route} {item}")
                    page.emulate_media(reduced_motion="reduce")
                    if not page.evaluate(
                        "matchMedia('(prefers-reduced-motion: reduce)').matches"
                    ):
                        raise AssertionError("reduced motion emulation failed")

                if name in {"mobile-large", "mobile-small"}:
                    if not metrics["menuVisible"] or not metrics["railInert"]:
                        raise AssertionError(f"{name}: initial mobile navigation state invalid")
                    page.locator("#mobileMenu").click()
                    opened = page.evaluate(
                        """() => ({
                          open: document.body.classList.contains('nav-open'),
                          expanded: document.querySelector('#mobileMenu').getAttribute('aria-expanded'),
                          inert: document.querySelector('#workspaceRail').inert,
                        })"""
                    )
                    page.locator('.nav-link[data-route="documents"]').click()
                    page.wait_for_timeout(50)
                    closed = page.evaluate(
                        """() => ({
                          hash: location.hash,
                          open: document.body.classList.contains('nav-open'),
                          expanded: document.querySelector('#mobileMenu').getAttribute('aria-expanded'),
                          inert: document.querySelector('#workspaceRail').inert,
                          title: document.querySelector('#workspaceTitle').textContent.trim(),
                        })"""
                    )
                    if not opened["open"] or opened["expanded"] != "true" or opened["inert"]:
                        raise AssertionError(f"{name}: mobile menu did not open {opened}")
                    if (
                        closed["hash"] != "#/documents"
                        or closed["open"]
                        or closed["expanded"] != "false"
                        or not closed["inert"]
                        or closed["title"] != "Documents"
                    ):
                        raise AssertionError(f"{name}: mobile route did not close menu {closed}")

                page.goto(f"{URL}#/documents", wait_until="networkidle")
                direct_title = page.locator("#workspaceTitle").inner_text()
                visible_direct = page.locator(".view:not([hidden])").get_attribute("id")
                if direct_title != "Documents" or visible_direct != "view-documents":
                    raise AssertionError(f"{name}: direct deep link failed")
                screenshot = OUTPUT / f"{name}.png"
                page.screenshot(path=str(screenshot), full_page=False)
                with Image.open(screenshot) as image:
                    non_blank = any(
                        low != high for low, high in image.convert("RGB").getextrema()
                    )
                    screenshot_size = list(image.size)
                    if screenshot_size != [width, height] or not non_blank:
                        raise AssertionError(f"{name}: invalid screenshot")
                reports.append(
                    {
                        "viewport": name,
                        "width": width,
                        "height": height,
                        "scrollWidth": metrics["scrollWidth"],
                        "clientWidth": metrics["clientWidth"],
                        "navLinks": metrics["navLinks"],
                        "views": metrics["views"],
                        "visibleViews": metrics["visibleViews"],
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
    if errors:
        raise AssertionError(f"Browser errors: {errors}")
    payload = {"status": "pass", "reports": reports}
    (ROOT / "reports" / "v11_day01_product_shell_qa.json").write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
