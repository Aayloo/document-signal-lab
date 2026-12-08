# Day 8 schema-constrained extractor contract

**Date:** 2026-12-08  
**Config:** `configs/llm_extractor_v1.json`  
**Output schema:** `schemas/llm_extraction_output.schema.json`

## Status

The extractor is implemented but **disabled by default**:

```json
{
  "enabled": false,
  "provider": "injected_client_only"
}
```

No real model was called. Tests use an injected fake client and a temporary
persistent cache.

## Contract

### Input

The model receives only:

- document ID, publisher, title, publication date and UTC availability;
- the five controlled field definitions and allowed labels;
- up to five pre-selected short evidence excerpts per document;
- fixed `excerpt_id`, locator and candidate-topic metadata;
- output rules prohibiting weights, expected returns and trade instructions.

The model never receives full reports or free access to the document corpus.

### Output

The model must return exactly:

- the original document ID;
- five fields;
- one controlled label per field;
- confidence `high`, `medium` or `low`;
- zero to three supplied evidence-excerpt IDs;
- a short rationale;
- `direct_trade_instruction = false`.

For any specific label, at least one valid evidence ID is required. Unknown IDs,
wrong-topic IDs, uncontrolled labels and trade instructions are rejected.

### Evidence hydration

The model cannot generate or modify quotations, URLs, locators or availability
times. Deterministic code:

1. resolves each returned excerpt ID;
2. copies the exact stored quote and locator;
3. marks the quote as exact;
4. leaves the result `not_reviewed`.

## Cache

- Format: append-only JSONL.
- Cache key: prompt version + model ID + canonical bundle hash.
- A cache hit bypasses the injected client.
- Only validated model responses are cached.
- Cache content remains outside versioned data.

## Verification

Mock-only tests cover:

- disabled-by-default behavior;
- successful schema validation;
- exact evidence hydration;
- persistent cache reuse;
- unknown evidence ID rejection;
- uncontrolled label rejection;
- specific label without evidence rejection;
- direct-trade instruction rejection;
- fixed candidate-excerpt input boundary.

## Limits

- Mock outputs prove contract enforcement, not model quality.
- No extraction accuracy or model comparison exists yet.
- The cache is local and file-based; concurrent writers are not coordinated.
- The prompt and schemas remain experimental until a real model run is
  explicitly approved.

