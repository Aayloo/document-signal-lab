# v1.1 Day 3 — Evidence browser

**Date:** 2026-12-23  
**Status:** accepted  
**Scope:** read-only 77-excerpt evidence browser and quote/source inspector

## GitHub-first reference

The required reference review was completed before UI implementation and is
recorded in
[v11_day03_github_reference.md](v11_day03_github_reference.md).

- Inspected snapshots: `dagster-io/dagster` (Apache-2.0),
  `HumanSignal/label-studio` (Apache-2.0),
  `docling-project/docling` (MIT) and the `FinRAG` search results led by
  `AI4Finance-Foundation/FinRAG` (Apache-2.0, anti-reference).
- Adopted: Dagster-style separation of artifact and lineage/status,
  Label Studio-style task stream plus focused detail surface, and
  Docling-style locator discipline. The product keeps the Day 1–2 light
  institutional workbench.
- Rejected: FinRAG-style chat/Q&A and answer-first citations; editable
  annotation, online learning and collaboration (Day 5); Dagster pipeline
  operations; new OCR/VLM extraction.
- Paid APIs/services/data used: **0**. Third-party code/assets copied: **0**.
- This workspace contains no chat box, answer generator, vector search or LLM
  summary.

## Built

- Generated all 77 evidence rows into `site/data.js` directly from
  `data_sources/evidence_catalog.json`, joined to manifest/extraction metadata.
- Added a searchable read-only Evidence browser with:
  - search across quote, excerpt ID, document ID, title, publisher, block ID,
    locator, section path, format, route and candidate fields;
  - combinable document, candidate-field, exact publication-date and linked
    confidence filters;
  - newest, oldest, excerpt-ID and linked-confidence sorting;
  - atomic result count, active-row state and an empty state with reset action;
  - URL state for every filter, sort and selected excerpt;
  - pointer and keyboard selection, including Enter and ArrowUp/ArrowDown.
- Added a read-only Evidence Inspector with:
  - full quote, excerpt ID, document identity and publication date;
  - explicit document → excerpt → block → locator → availability trace with
    full block ID, legacy locator string, section/page, block offsets, quote
    length and citation method;
  - quote and document SHA-256;
  - direct public source link and an internal link to the Documents inspector;
  - validation state showing `candidate_unreviewed`,
    `not_started_day4_scope`, deterministic selection and no direct trade
    instruction;
  - a copy-link button that copies the current filters + selected excerpt deep
    link and provides live success/failure feedback.
- Because the frozen evidence catalog has no excerpt-classification confidence,
  the UI does not invent one. `Linked confidence` is deterministically derived
  from the highest provisional field confidence among the excerpt's candidate
  topics. It is labelled:
  - provisional and non-human;
  - linked field confidence, not excerpt accuracy;
  - not independent human gold and not an investment conclusion.
- Added Day 3 contract/browser tests without changing frozen v1.0 excerpts,
  annotations, monthly signals, overlays or backtest results.

## Acceptance evidence

| Requirement | Evidence |
| --- | --- |
| Every excerpt traces to its document and block | Unit tests reconcile all 77 rows to catalog IDs, document IDs, block IDs, quote text, offsets, locators and hashes; browser QA compares all 77 rendered quotes with the bundle |
| Search and filters combine | Quote search returns the deterministic expected set; Fed + `rate_direction` + 2025-01-29 + high linked confidence returns exactly `FED_FOMC_20250129_E04`; low-confidence returns 3 and `risk_appetite` returns 7 |
| Date and confidence details work | Exact date `2026-11-18` returns its expected excerpt set; low filter returns the 3 provisional low rows; confidence sort is monotonic and ties resolve by date/ID |
| Keyboard selection works | Enter selects the focused excerpt, ArrowDown selects the next excerpt and focus remains on the selected row |
| Copy-link works | Playwright grants clipboard permissions, clicks Copy, reads the clipboard and confirms it equals the live filtered/selected URL |
| URL state works | Filters and selected excerpt survive reload; a shared document/topic/date/confidence/excerpt deep link restores controls, selected row and inspector |
| Empty state works | An impossible search shows `0 of 77 excerpts`, replaces the list and the reset action restores all 77 |
| Source inspector works | Selected excerpt shows full quote, source link, document/block/locator chain, validation state, linked confidence boundary and both hashes |

## Validation

```text
python scripts/build_research_page_data.py   passed
python -m pytest -q                          114 passed
python scripts/qa_product_shell.py           passed
```

The browser report is
[v11_day03_evidence_browser_qa.json](v11_day03_evidence_browser_qa.json).

- 1440, 1024, 768, 390, 375 and 812×375 all pass.
- All six viewports render 77 evidence rows and open the Evidence Inspector.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum control height: **44px** in the browser, Evidence Inspector and the
  regression-checked Documents workspace.
- Both Documents and Evidence screenshots are non-blank and match the requested
  viewport sizes.
- Existing seven-route routing, mobile navigation, reduced-motion emulation and
  Day 2 document-library interactions still pass.
- Screenshots are generated locally under `tmp/qa-v11-day03/`.

## Boundary and residual risk

- `Linked confidence` is a derived join to the frozen provisional field
  reference, not a confidence score for an excerpt label. The reference is
  agent-assisted, non-human and marked `independent_of_baseline: false`.
- The 77 excerpts are deterministic keyword sentence windows, not validated
  model output. No accuracy claim, LLM call, live PnL or Alpha claim is made.
- The site remains a static research prototype; `site/data.js` must be
  regenerated whenever the source, extraction, evidence or provisional-reference
  artifacts change.
- QA is automated DOM, interaction, geometry, accessibility-state, clipboard and
  screenshot verification; it is not claimed as a human visual-design review.
- Field-level baseline/reference comparison (Day 4), manual review (Day 5),
  timeline (Day 6), overlay studio (Day 7), backtest/attribution, lineage and
  presentation mode remain later approved days.

## Next workday

On the next approved working day, execute v1.1 Day 4 only: after recording a
new GitHub-first reference review, build the 16×5 signal-quality matrix
comparing deterministic baseline and provisional reference, reconcile 24 exact
agreements, keep the non-human warning persistent, and let a selected cell open
both evidence sets. Do not add manual editing, LLM calls or Day 5 features.
