"""Browser-check the existing interview-training project menu entry."""

from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BOARD = Path(r"C:\Users\Xie Yulong\Desktop\职业发展可视化看板")
TRAINING = BOARD / "apps" / "interview_training" / "index.html"
PORT = 8770
URL = f"http://127.0.0.1:{PORT}/apps/interview_training/index.html"
EXPECTED = "../../../../Documents/ChatGPT/面试/document-signal-lab/site/index.html"


def wait_for(url: str, timeout: float = 10.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1) as response:
                if 200 <= response.status < 300:
                    return
        except Exception:
            time.sleep(0.1)
    raise RuntimeError("Timed out waiting for training page server.")


def main() -> None:
    server = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=BOARD,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_for(URL)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel="chrome", headless=True)
            reports = []
            for name, viewport in (
                ("desktop", {"width": 1440, "height": 1000}),
                ("mobile", {"width": 390, "height": 844}),
            ):
                page = browser.new_page(viewport=viewport)
                page.goto(URL, wait_until="networkidle")
                button = page.locator("#projectBtn")
                if not button.is_visible():
                    diagnostic = page.evaluate(
                        """() => {
                          const node = document.querySelector('#projectBtn');
                          const rect = node.getBoundingClientRect();
                          return {
                            innerWidth,
                            display: getComputedStyle(node).display,
                            visibility: getComputedStyle(node).visibility,
                            rect: {x: rect.x, y: rect.y, width: rect.width, height: rect.height},
                            topbar: getComputedStyle(document.querySelector('.topbar')).display
                          };
                        }"""
                    )
                    raise AssertionError(f"{name}: project button not visible {diagnostic}")
                button.click()
                item = page.locator("#projectMenu a", has_text="03 · Document Signal Lab")
                opened = "open" in (page.locator("#projectMenu").get_attribute("class") or "")
                visible = item.is_visible()
                href = item.get_attribute("href")
                target_exists = (TRAINING.parent / href).resolve().is_file()
                if not opened or not visible or href != EXPECTED or not target_exists:
                    raise AssertionError(
                        f"{name}: menu entry failed "
                        f"{opened=}/{visible=}/{href=}/{target_exists=}"
                    )
                reports.append(
                    {
                        "viewport": name,
                        "menu_open": opened,
                        "item_visible": visible,
                        "href": href,
                        "target_exists": target_exists,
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
    payload = {"status": "pass", "entry": "项目实战 → 03 · Document Signal Lab", "reports": reports}
    (ROOT / "reports" / "day15_training_entry_qa.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
