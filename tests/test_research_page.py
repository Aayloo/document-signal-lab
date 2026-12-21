from __future__ import annotations

import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _page_data() -> dict:
    source = (PROJECT_ROOT / "site" / "data.js").read_text(encoding="utf-8")
    prefix = "window.DSL_DATA = "
    assert source.startswith(prefix)
    return json.loads(source[len(prefix) :].rstrip().removesuffix(";"))


def test_page_structure_semantics_and_offline_assets():
    html = (PROJECT_ROOT / "site" / "legacy-v1.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "html.parser")
    assert soup.html.get("lang") == "zh-Hans"
    assert soup.select_one('meta[name="viewport"]')
    assert soup.select_one("a.skip")
    assert [node.get("src") for node in soup.select("script[src]")] == ["data.js"]
    assert len(soup.find_all("h1")) == 1
    assert len(soup.select("main section")) == 9
    ids = {node["id"] for node in soup.select("[id]")}
    for anchor in soup.select('a[href^="#"]'):
        assert anchor["href"][1:] in ids


def test_page_states_scope_negative_result_and_nonclaims():
    html = (PROJECT_ROOT / "site" / "legacy-v1.html").read_text(encoding="utf-8")
    for phrase in (
        "24 / 80",
        "30.0%",
        "10.40% → 10.48%",
        "+0.08 pp",
        "不是独立人工 gold",
        "不能称为 accuracy",
        "Paper research",
        "不构成投资建议",
        "真实模型调用为 0",
    ):
        assert phrase in html
    assert "chat" not in html.lower()
    assert "rag" not in html.lower() or "不是" in html


def test_page_has_no_emoji_icons_and_accessibility_hooks():
    html = (PROJECT_ROOT / "site" / "legacy-v1.html").read_text(encoding="utf-8")
    assert not re.search(r"[\U0001F300-\U0001FAFF]", html)
    assert "prefers-reduced-motion" in html
    assert ":focus-visible" in html
    assert 'role="img"' in html
    assert "aria-live" in html
    assert "查看月度数据表" in html


def test_page_data_matches_versioned_artifacts():
    page = _page_data()
    quality = _load("data_sources/baseline_evaluation_full_v1.json")
    overlay = _load("data_sources/overlay_requests_v1.json")
    backtest = _load("data_sources/backtest_integration_v1.json")
    assert page["quality"]["summary"] == quality["summary"]
    assert page["quality"]["fields"] == quality["fields"]
    assert page["overlay"]["summary"] == overlay["summary"]
    assert len(page["overlay"]["requests"]) == len(overlay["requests"]) == 13
    assert page["backtest"]["metrics"] == backtest["metrics"]
    assert page["backtest"]["monthly"] == backtest["monthly"]
    assert page["backtest"]["contributionGroups"] == backtest["contribution_groups"]


def test_light_palette_text_contrast_meets_body_threshold():
    def luminance(hex_value: str) -> float:
        rgb = [int(hex_value[index : index + 2], 16) / 255 for index in (0, 2, 4)]
        linear = [
            value / 12.92
            if value <= 0.04045
            else ((value + 0.055) / 1.055) ** 2.4
            for value in rgb
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    def ratio(first: str, second: str) -> float:
        high, low = sorted((luminance(first), luminance(second)), reverse=True)
        return (high + 0.05) / (low + 0.05)

    assert ratio("17251f", "fffcf5") >= 4.5
    assert ratio("40534b", "fffcf5") >= 4.5
    assert ratio("64736d", "fffcf5") >= 4.5
    assert ratio("245d78", "fffcf5") >= 4.5


def test_browser_qa_report_covers_desktop_to_mobile_landscape():
    report = _load("reports/day14_browser_qa.json")
    assert report["status"] == "pass"
    names = {item["viewport"] for item in report["reports"]}
    assert names == {
        "desktop",
        "laptop",
        "tablet",
        "mobile-large",
        "mobile-small",
        "mobile-landscape",
    }
    for item in report["reports"]:
        assert item["scrollWidth"] == item["clientWidth"]
        assert item["monthButtons"] == 9
        assert item["monthlyRows"] == 13
        assert item["chartPaths"] == 2
        assert item["attributionRows"] == 4
        assert item["minTouchHeight"] >= 44
        assert item["nonBlank"] is True


def test_day14_log_records_visual_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 14 — 2026-12-16" in log
    assert "Day 15 唯一动作" in log
    assert "2026-12-17" in log
    assert "375" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log

