from __future__ import annotations

import hashlib
import json

import pytest
from jsonschema import Draft202012Validator

from document_signal_lab.contracts import ANNOTATION_FIELDS, PROJECT_ROOT


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _sha(relative: str) -> str:
    return hashlib.sha256((PROJECT_ROOT / relative).read_bytes()).hexdigest()


def test_annotation_batch_metadata_and_individual_schemas():
    batch_schema = _load("schemas/annotation_batch.schema.json")
    document_schema = _load("schemas/document_annotation.schema.json")
    batch = _load("annotations/batch_01/batch.json")
    Draft202012Validator.check_schema(batch_schema)
    Draft202012Validator(batch_schema).validate(batch)
    validator = Draft202012Validator(document_schema)
    assert len(batch["documents"]) == 8
    for document in batch["documents"]:
        validator.validate(document)
        assert set(document["fields"]) == set(ANNOTATION_FIELDS)


def test_annotation_batch_is_provisional_and_not_called_human_gold():
    batch = _load("annotations/batch_01/batch.json")
    assert batch["review_mode"] == "agent_assisted_source_review"
    assert batch["human_reviewed"] is False
    assert batch["baseline_visible"] is True
    assert batch["independent_of_baseline"] is False
    assert batch["intended_use"].endswith("pending_independent_human_review")
    assert all(document["human_reviewed"] is False for document in batch["documents"])
    assert all(
        document["direct_trade_instruction"] is False
        for document in batch["documents"]
    )


def test_annotation_batch_provenance_hashes_reconcile():
    batch = _load("annotations/batch_01/batch.json")
    assert batch["decisions_sha256"] == _sha(
        "annotations/batch_01/review_decisions_v1.json"
    )
    assert batch["source_manifest_sha256"] == _sha("data_sources/manifest.json")
    assert batch["extraction_manifest_sha256"] == _sha(
        "data_sources/text_extraction_manifest.json"
    )
    assert batch["evidence_catalog_sha256"] == _sha(
        "data_sources/evidence_catalog.json"
    )
    assert batch["baseline_sha256"] == _sha(
        "data_sources/deterministic_baseline_v1.json"
    )


def test_annotation_evidence_is_locator_backed_when_local_text_exists():
    extraction = _load("data_sources/text_extraction_manifest.json")
    batch = _load("annotations/batch_01/batch.json")
    blocks_by_document_locator: dict[tuple[str, str], dict] = {}
    for item in extraction["documents"][:8]:
        path = PROJECT_ROOT / item["blocks_file"]
        if not path.exists():
            pytest.skip("Local extracted blocks are intentionally gitignored.")
        for line in path.read_text(encoding="utf-8").splitlines():
            block = json.loads(line)
            blocks_by_document_locator[(item["document_id"], block["locator"])] = block

    for document in batch["documents"]:
        for field in ANNOTATION_FIELDS:
            evidence_items = document["fields"][field]["evidence"]
            assert 1 <= len(evidence_items) <= 3
            for evidence in evidence_items:
                if evidence["quote"] is None:
                    assert evidence["quote_is_exact"] is False
                    assert evidence["locator"].startswith("full-document screening")
                    continue
                block = blocks_by_document_locator[
                    (document["document_id"], evidence["locator"])
                ]
                assert evidence["quote"] in block["text"]
                assert evidence["quote_is_exact"] is True


def test_annotation_batch_has_expected_document_scope():
    batch = _load("annotations/batch_01/batch.json")
    manifest = _load("data_sources/manifest.json")
    expected = [item["document_id"] for item in manifest["documents"][:8]]
    actual = [item["document_id"] for item in batch["documents"]]
    assert actual == expected
    record_count = sum(len(document["fields"]) for document in batch["documents"])
    assert record_count == 40


def test_day6_log_records_provisional_annotation_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 6 — 2026-12-04" in log
    assert "Day 7 唯一动作" in log
    assert "2026-12-07" in log
    assert "agent-assisted" in log.lower()
    assert "不调用 LLM" in log or "Do not call an LLM" in log

