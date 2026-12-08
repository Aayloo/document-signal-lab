from __future__ import annotations

import copy
import json
from pathlib import Path
from uuid import uuid4

import pytest

from document_signal_lab.contracts import PROJECT_ROOT
from document_signal_lab.llm_extractor import (
    ExtractorDisabledError,
    ExtractionValidationError,
    JsonlCache,
    build_bundle,
    run_document_extraction,
)


def _load(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


def _fixture() -> tuple[dict, dict, dict, dict, dict]:
    source_manifest = _load("data_sources/manifest.json")
    catalog = _load("data_sources/evidence_catalog.json")
    config = _load("configs/llm_extractor_v1.json")
    schema = _load("schemas/llm_extraction_output.schema.json")
    document = source_manifest["documents"][0]
    excerpts = [
        item
        for item in catalog["excerpts"]
        if item["document_id"] == document["document_id"]
    ]
    bundle = build_bundle(document, excerpts, config)
    return bundle, config, schema, catalog, source_manifest


def _valid_response(bundle: dict) -> dict:
    by_topic = {}
    for excerpt in bundle["evidence_excerpts"]:
        for topic in excerpt["candidate_topics"]:
            by_topic.setdefault(topic, excerpt["excerpt_id"])

    def field(topic: str, label: str) -> dict:
        evidence_id = by_topic.get(topic)
        return {
            "label": label,
            "confidence": "medium",
            "evidence_excerpt_ids": [evidence_id] if evidence_id else [],
            "rationale": f"Controlled test rationale for {topic}.",
        }

    return {
        "document_id": bundle["document"]["document_id"],
        "fields": {
            "market_stance": field("market_stance", "risk_on"),
            "inflation_focus": field("inflation_focus", "above_target"),
            "rate_direction": field("rate_direction", "hold"),
            "risk_appetite": field("risk_appetite", "not_mentioned"),
            "horizon": field("horizon", "unclear"),
        },
        "direct_trade_instruction": False,
    }


def _cache_path() -> Path:
    return (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "test-cache"
        / f"{uuid4().hex}.jsonl"
    )


class FakeClient:
    model_id = "fake-model-v1"

    def __init__(self, response: dict):
        self.response = response
        self.calls = 0

    def extract(self, bundle: dict) -> dict:
        self.calls += 1
        return copy.deepcopy(self.response)


def test_extractor_is_disabled_by_default():
    bundle, config, schema, _, _ = _fixture()
    client = FakeClient(_valid_response(bundle))
    cache = JsonlCache(PROJECT_ROOT / "tmp" / "test-cache-disabled.jsonl")
    with pytest.raises(ExtractorDisabledError):
        run_document_extraction(bundle, client, cache, schema, config)
    assert client.calls == 0
    assert config["enabled"] is False
    assert config["provider"] == "injected_client_only"


def test_mocked_output_is_validated_hydrated_and_not_human_reviewed():
    bundle, config, schema, _, _ = _fixture()
    response = _valid_response(bundle)
    client = FakeClient(response)
    cache_path = _cache_path()
    try:
        cache = JsonlCache(cache_path)
        result = run_document_extraction(
            bundle,
            client,
            cache,
            schema,
            config,
            enabled=True,
        )
        assert result["label_source"] == "llm_structured_v1"
        assert result["human_review_status"] == "not_reviewed"
        assert result["direct_trade_instruction"] is False
        assert client.calls == 1
        for field in result["fields"].values():
            for evidence in field["evidence"]:
                assert evidence["quote"]
                assert evidence["locator"]
                assert evidence["quote_is_exact"] is True
    finally:
        cache_path.unlink(missing_ok=True)


def test_persistent_cache_prevents_duplicate_model_call():
    bundle, config, schema, _, _ = _fixture()
    client = FakeClient(_valid_response(bundle))
    cache_path = _cache_path()
    try:
        cache = JsonlCache(cache_path)
        first = run_document_extraction(
            bundle, client, cache, schema, config, enabled=True
        )
        second = run_document_extraction(
            bundle, client, cache, schema, config, enabled=True
        )
        assert client.calls == 1
        assert first["cache_hit"] is False
        assert second["cache_hit"] is True
        assert first["cache_key"] == second["cache_key"]
        assert first["fields"] == second["fields"]
    finally:
        cache_path.unlink(missing_ok=True)


@pytest.mark.parametrize(
    "mutate, message",
    [
        (
            lambda output: output["fields"]["market_stance"].update(
                evidence_excerpt_ids=["UNKNOWN_EXCERPT"]
            ),
            "unknown evidence",
        ),
        (
            lambda output: output["fields"]["market_stance"].update(
                label="BUY_NOW"
            ),
            "controlled vocabulary",
        ),
        (
            lambda output: output["fields"]["market_stance"].update(
                evidence_excerpt_ids=[]
            ),
            "without evidence",
        ),
        (
            lambda output: output.update(direct_trade_instruction=True),
            "False was expected",
        ),
    ],
)
def test_invalid_model_outputs_are_rejected(mutate, message):
    bundle, config, schema, _, _ = _fixture()
    response = _valid_response(bundle)
    mutate(response)
    cache = JsonlCache(_cache_path())
    with pytest.raises(ExtractionValidationError, match=message):
        run_document_extraction(
            bundle,
            FakeClient(response),
            cache,
            schema,
            config,
            enabled=True,
        )
    assert not cache.path.exists()


def test_model_bundle_contains_only_fixed_excerpt_evidence():
    bundle, config, _, catalog, source_manifest = _fixture()
    document = source_manifest["documents"][0]
    expected_ids = {
        item["excerpt_id"]
        for item in catalog["excerpts"]
        if item["document_id"] == document["document_id"]
    }
    actual_ids = {item["excerpt_id"] for item in bundle["evidence_excerpts"]}
    assert actual_ids == expected_ids
    assert bundle["system_prompt"] == config["system_prompt"]
    assert "portfolio weights" in bundle["system_prompt"]
    assert all("quote" in item and "locator" in item for item in bundle["evidence_excerpts"])


def test_day8_log_records_mock_only_scope():
    log = (PROJECT_ROOT / "logs" / "PROJECT_LOG.md").read_text(encoding="utf-8")
    assert "## Day 8 — 2026-12-08" in log
    assert "Day 9 唯一动作" in log
    assert "2026-12-09" in log
    assert "mock" in log.lower()
    assert "real model" in log.lower() or "真实模型" in log

