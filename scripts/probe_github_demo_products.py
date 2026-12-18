"""Read-only UI structure probe for GitHub-linked product demos."""

from __future__ import annotations

import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "tmp" / "benchmark"
OUTPUT.mkdir(parents=True, exist_ok=True)

SOURCES = (
    ("OpenBB", "https://openbb.co"),
    ("Fincept Terminal", "https://fincept.in"),
    ("jQuantStats", "https://jebel-quant.github.io/jquantstats/gallery/"),
    ("PersonalTerminal", "https://personal-terminal-delta.vercel.app"),
    ("The Invest Lab", "https://theinvestlab.com"),
)


def main() -> None:
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", headless=True)
        for name, url in SOURCES:
            page = browser.new_page(viewport={"width": 1440, "height": 1000})
            error = None
            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=30_000)
                page.wait_for_timeout(1800)
                result = page.evaluate(
                    """() => {
                      const visible = node => {
                        const style = getComputedStyle(node);
                        const rect = node.getBoundingClientRect();
                        return style.display !== 'none' && style.visibility !== 'hidden' &&
                          rect.width > 1 && rect.height > 1;
                      };
                      const labels = nodes => [...nodes].filter(visible)
                        .map(node => node.innerText.trim().replace(/\\s+/g, ' '))
                        .filter(Boolean).slice(0, 30);
                      const text = document.body.innerText.replace(/\\s+/g, ' ').trim();
                      return {
                        title: document.title,
                        scrollWidth: document.documentElement.scrollWidth,
                        clientWidth: document.documentElement.clientWidth,
                        headings: labels(document.querySelectorAll('h1,h2,h3')).slice(0, 16),
                        links: labels(document.querySelectorAll('a')).slice(0, 20),
                        buttons: labels(document.querySelectorAll('button')).slice(0, 16),
                        inputs: [...document.querySelectorAll('input,select')].filter(visible).length,
                        textSample: text.slice(0, 1600),
                      };
                    }"""
                )
                screenshot = OUTPUT / f"{name.lower().replace(' ', '-')}.png"
                page.screenshot(path=str(screenshot), full_page=False)
                results.append(
                    {
                        "name": name,
                        "url": url,
                        "status": response.status if response else None,
                        **result,
                    }
                )
            except Exception as exc:
                error = str(exc)
                results.append({"name": name, "url": url, "error": error})
            page.close()
        browser.close()
    (OUTPUT / "summary.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(results, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
