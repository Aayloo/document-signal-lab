"""Disabled-by-default, schema-constrained extraction adapter."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from jsonschema import Draft202012Validator


class ExtractorDisabledError(RuntimeError):
    """Raised when extraction is requested without an explicit enable switch."""


class ExtractionValidationError(ValueError):
    """Raised when a model response violates the extraction contract."""


class ModelClient(Protocol):
    model_id: str

    def extract(self, bundle: dict[str, Any]) -> dict[str, Any]:
        """Return a raw model response for one document bundle."""


def _canonical(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class JsonlCache:
    """Small persistent append-only cache keyed by prompt and bundle identity."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def _read(self) -> dict[str, dict[str, Any]]:
        if not self.path.exists():
            return {}
        records = {}
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                records[record["key"]] = record
        return records

    def get(self, key: str) -> dict[str, Any] | None:
        return self._read().get(key)

    def put(self, key: str, response: dict[str, Any], metadata: dict[str, Any]) -> None:
        existing = self.get(key)
        if existing is not None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "key": key,
            "created_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "response": response,
            **metadata,
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def build_bundle(
    document: dict[str, Any],
    excerpts: list[dict[str, Any]],
    extractor_config: dict[str, Any],
) -> dict[str, Any]:
    """Create the only context the model is allowed to receive."""
    return {
        "prompt_version": extractor_config["prompt_version"],
        "system_prompt": extractor_config["system_prompt"],
        "document": {
            "document_id": document["document_id"],
            "publisher": document["publisher"],
            "title": document["title"],
            "publication_date": document["publication_date"],
            "available_at_utc": document["available_at_utc"],
        },
        "field_definitions": extractor_config["field_definitions"],
        "evidence_excerpts": [
            {
                "excerpt_id": item["excerpt_id"],
                "locator": item["locator"],
                "quote": item["quote"],
                "candidate_topics": item["candidate_topics"],
            }
            for item in excerpts
        ],
        "output_rules": {
            "return_exact_document_id": True,
            "one_label_per_field": True,
            "specific_label_requires_evidence": True,
            "allowed_evidence_ids_are_supplied_only": True,
            "direct_trade_instruction": False
        }
    }


def _validate_response(
    response: dict[str, Any],
    bundle: dict[str, Any],
    schema: dict[str, Any],
    config: dict[str, Any],
) -> None:
    try:
        Draft202012Validator(schema).validate(response)
    except Exception as exc:
        raise ExtractionValidationError(str(exc)) from exc

    if response["document_id"] != bundle["document"]["document_id"]:
        raise ExtractionValidationError("Model changed the document ID.")

    excerpts = {
        item["excerpt_id"]: item for item in bundle["evidence_excerpts"]
    }
    expected_fields = set(config["field_definitions"])
    if set(response["fields"]) != expected_fields:
        raise ExtractionValidationError("Model did not return the exact five fields.")

    for field, payload in response["fields"].items():
        allowed_labels = config["field_definitions"][field]["labels"]
        if payload["label"] not in allowed_labels:
            raise ExtractionValidationError(
                f"{field} label {payload['label']!r} is outside the controlled vocabulary."
            )
        evidence_ids = payload["evidence_excerpt_ids"]
        unknown = set(evidence_ids) - set(excerpts)
        if unknown:
            raise ExtractionValidationError(
                f"{field} cites unknown evidence IDs: {sorted(unknown)}"
            )
        wrong_topic = [
            excerpt_id
            for excerpt_id in evidence_ids
            if field not in excerpts[excerpt_id]["candidate_topics"]
        ]
        if wrong_topic:
            raise ExtractionValidationError(
                f"{field} cites excerpts not tagged for the field: {wrong_topic}"
            )
        if payload["label"] not in {"unclear", "not_mentioned"} and not evidence_ids:
            raise ExtractionValidationError(
                f"{field} uses a specific label without evidence."
            )
        if len(payload["rationale"]) > config["max_rationale_chars"]:
            raise ExtractionValidationError(
                f"{field} rationale exceeds {config['max_rationale_chars']} characters."
            )


def run_document_extraction(
    bundle: dict[str, Any],
    client: ModelClient,
    cache: JsonlCache,
    schema: dict[str, Any],
    config: dict[str, Any],
    *,
    enabled: bool = False,
) -> dict[str, Any]:
    """Run one document only after explicit enablement, then hydrate evidence."""
    if not enabled:
        raise ExtractorDisabledError("LLM extraction is disabled by default.")

    prompt_version = config["prompt_version"]
    model_id = getattr(client, "model_id", "unknown")
    key = _sha256(
        _canonical(
            {
                "prompt_version": prompt_version,
                "model_id": model_id,
                "bundle": bundle,
            }
        )
    )
    cached = cache.get(key)
    if cached is None:
        raw_response = client.extract(bundle)
        _validate_response(raw_response, bundle, schema, config)
        cache.put(
            key,
            raw_response,
            {"prompt_version": prompt_version, "model_id": model_id},
        )
        cache_hit = False
    else:
        raw_response = cached["response"]
        _validate_response(raw_response, bundle, schema, config)
        cache_hit = True

    excerpts = {
        item["excerpt_id"]: item for item in bundle["evidence_excerpts"]
    }
    hydrated_fields = {}
    for field, payload in raw_response["fields"].items():
        hydrated_fields[field] = {
            "label": payload["label"],
            "confidence": payload["confidence"],
            "rationale": payload["rationale"],
            "evidence": [
                {
                    "excerpt_id": excerpt_id,
                    "locator": excerpts[excerpt_id]["locator"],
                    "quote": excerpts[excerpt_id]["quote"],
                    "quote_is_exact": True,
                }
                for excerpt_id in payload["evidence_excerpt_ids"]
            ]
        }

    return {
        "document_id": bundle["document"]["document_id"],
        "prompt_version": prompt_version,
        "model_id": model_id,
        "cache_key": key,
        "cache_hit": cache_hit,
        "label_source": "llm_structured_v1",
        "human_review_status": "not_reviewed",
        "fields": hydrated_fields,
        "direct_trade_instruction": False,
    }


def bundle_hash(bundle: dict[str, Any]) -> str:
    return _sha256(_canonical(bundle))

