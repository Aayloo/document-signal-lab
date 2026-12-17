from __future__ import annotations

import json
import re
from pathlib import Path

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def test_release_qa_report_is_structurally_complete():
    report = _load("reports/day15_release_qa.json")
    assert report["status"] in {"pass", "fail"}
    assert report["completion"] == "15/15 accepted milestones"
    assert report["details"]["browser_qa"]["viewports"] == 6
    assert "tests" in report["details"]
    assert "forbidden_paths" in report["details"]
    assert "secret_hits" in report["details"]
    assert "missing_required_artifacts" in report["details"]
    assert report["details"]["training_entry"]["target_exists"] is True


def test_release_contains_required_legal_and_presentation_files():
    for relative in (
        "LICENSE",
        "site/index.html",
        "site/data.js",
        "docs/PRESENTATION_3_MIN_ZH.md",
        "docs/PRESENTATION_10_MIN_ZH.md",
        "docs/PRESENTATION_5_MIN_EN.md",
        "docs/PRESENTATION_QA.md",
        "reports/day14_browser_qa.json",
        "reports/day15_release_qa.json",
    ):
        assert (PROJECT_ROOT / relative).is_file(), relative
    assert "MIT License" in (PROJECT_ROOT / "LICENSE").read_text(encoding="utf-8")


def test_narratives_have_useful_presentation_lengths():
    three = (PROJECT_ROOT / "docs" / "PRESENTATION_3_MIN_ZH.md").read_text(
        encoding="utf-8"
    )
    ten = (PROJECT_ROOT / "docs" / "PRESENTATION_10_MIN_ZH.md").read_text(
        encoding="utf-8"
    )
    english = (PROJECT_ROOT / "docs" / "PRESENTATION_5_MIN_EN.md").read_text(
        encoding="utf-8"
    )
    assert 400 <= len(three) <= 1500
    assert 1800 <= len(ten) <= 5000
    assert 600 <= len(re.findall(r"[A-Za-z]+(?:['-][A-Za-z]+)?", english)) <= 1000
    for text in (three, ten, english):
        assert "24" in text and "80" in text
        assert "0.08" in text
        assert "paper" in text.lower() or "纸面" in text


def test_training_platform_menu_entry_and_resolved_target():
    page = Path(
        r"C:\Users\Xie Yulong\Desktop\职业发展可视化看板\apps\interview_training\index.html"
    )
    html = page.read_text(encoding="utf-8")
    href = "../../../../Documents/ChatGPT/面试/document-signal-lab/site/index.html"
    assert "03 · Document Signal Lab" in html
    assert href in html
    assert (page.parent / href).resolve().is_file()
    qa = _load("reports/day15_training_entry_qa.json")
    assert qa["status"] == "pass"
    assert {item["viewport"] for item in qa["reports"]} == {"desktop", "mobile"}
    assert all(
        item["menu_open"]
        and item["item_visible"]
        and item["target_exists"]
        for item in qa["reports"]
    )


def test_final_audit_is_explicitly_not_live_pnl_or_alpha():
    audit = (PROJECT_ROOT / "reports" / "day15_final_release_audit.md").read_text(
        encoding="utf-8"
    )
    lower = audit.lower()
    assert "not live pnl" in lower
    assert "does not claim" in lower
    assert "independent human" in lower


def test_day15_log_records_completion_without_claiming_alpha():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 15 — 2026-12-17" in log
    assert "15 / 15" in log
    assert "不调用真实模型" in log or "Do not call a real model" in log
    assert "alpha" in log.lower()

