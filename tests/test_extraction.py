from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from document_signal_lab.contracts import PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_extraction_manifest_has_full_coverage_and_preserves_scope():
    audit = _load("data_sources/text_extraction_manifest.json")
    assert audit["schema_version"] == "text-extraction-manifest-v1"
    assert audit["field_extraction_status"] == "not_started_day3_scope"
    assert audit["raw_text_committed"] is False
    assert len(audit["documents"]) == 16
    assert audit["summary"]["pass"] == 16
    assert audit["summary"]["review"] == 0
    assert audit["summary"]["minimum_locator_coverage"] == 1.0
    assert all(item["status"] == "pass" for item in audit["documents"])


def test_extraction_manifest_provenance_hashes_reconcile():
    audit = _load("data_sources/text_extraction_manifest.json")
    assert audit["source_manifest_sha256"] == _sha(audit["source_manifest"])
    assert audit["extractor_config_sha256"] == _sha(audit["extractor_config"])


def test_html_and_pdf_routes_are_explicit_and_no_ocr_was_run():
    audit = _load("data_sources/text_extraction_manifest.json")
    html_documents = [item for item in audit["documents"] if item["format"] == "html"]
    pdf_documents = [item for item in audit["documents"] if item["format"] == "pdf"]
    assert len(html_documents) == 14
    assert len(pdf_documents) == 2
    assert all(item["parser"] == "beautifulsoup4-html.parser" for item in html_documents)
    assert all(item["parser"] == "pypdf" for item in pdf_documents)
    assert all(item["heading_count"] >= 1 for item in html_documents)
    assert all(item["text_page_ratio"] >= 0.8 for item in pdf_documents)


def test_pdf_page_map_accounts_for_all_pages():
    audit = _load("data_sources/text_extraction_manifest.json")
    for item in (entry for entry in audit["documents"] if entry["format"] == "pdf"):
        assert item["page_count"] == item["text_page_count"] + item["empty_page_count"]
        assert item["text_page_count"] >= 1
        assert item["section_count"] == item["text_page_count"]


def test_local_text_and_block_artifacts_reconcile_when_present():
    audit = _load("data_sources/text_extraction_manifest.json")
    output_directory = PROJECT_ROOT / audit["output_directory"]
    if not output_directory.exists():
        pytest.skip("Processed extracts are intentionally gitignored.")

    assert len(list(output_directory.glob("*.txt"))) == 16
    assert len(list(output_directory.glob("*.blocks.jsonl"))) == 16
    for item in audit["documents"]:
        text_path = PROJECT_ROOT / item["text_file"]
        blocks_path = PROJECT_ROOT / item["blocks_file"]
        assert hashlib.sha256(text_path.read_bytes()).hexdigest() == item["text_sha256"]
        assert hashlib.sha256(blocks_path.read_bytes()).hexdigest() == item["blocks_sha256"]
        rows = [
            json.loads(line)
            for line in blocks_path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        assert len(rows) == item["block_count"]
        assert len({row["block_id"] for row in rows}) == len(rows)
        assert len({row["locator"] for row in rows}) == len(rows)
        assert all(row["locator"] for row in rows)
        assert all(row["text_chars"] == len(row["text"]) for row in rows)


def test_processed_text_is_ignored_by_git():
    ignore_file = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "data/processed/" in ignore_file


def test_day3_log_records_scope_and_next_action():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 3 — 2026-12-01" in log
    assert "Day 4 唯一动作" in log
    assert "2026-12-02" in log
    assert "not classify" in log.lower() or "不分类" in log

