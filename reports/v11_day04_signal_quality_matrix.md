# v1.1 Day 4 — Signal quality matrix

**Date:** 2026-12-24  
**Status:** accepted  
**Scope:** read-only 16×5 baseline/reference comparison matrix

## GitHub-first reference

The required reference review was completed before UI implementation and is
recorded in
[v11_day04_github_reference.md](v11_day04_github_reference.md).

- Inspected snapshots: `microsoft/qlib` (MIT),
  `QuantConnect/Lean` (Apache-2.0), `evidentlyai/evidently` (Apache-2.0) and
  `fivetran/great_expectations` (Apache-2.0).
- Adopted: Qlib-style research domains, Evidently-style side-by-side comparison
  and explicit pass/fail language, Great Expectations-style discrepancy
  inspection, and the current light institutional workbench.
- Rejected: model training/online serving, monitoring/Cloud/alerting,
  data-quality editors, trading-engine scope and color-only heatmaps.
- Paid APIs/services/data used: **0**. Third-party code/assets copied: **0**.

## Built

- Generated the full 80-comparison browser contract from
  `data_sources/baseline_evaluation_full_v1.json`.
- Added a second URL-addressable view inside the existing Evidence & Review
  workspace:
  - `#/evidence` remains the Day 3 excerpt browser;
  - `#/evidence?mode=matrix` opens the Day 4 quality matrix;
  - the local mode tabs preserve the seven-route product shell.
- Built the 16-document × 5-field matrix showing both labels, both confidence
  levels, comparison state and error-category column/row context.
- Added explicit text + original SVG icons for every state:
  - 24 exact agreements;
  - 5 conflicting specific labels;
  - 45 cases where baseline abstained and reference gave a specific label;
  - 6 abstention-state mismatches.
- Added combinable filters for:
  - agreement (`all`, `agreements`, `differences`);
  - error category (conflict, baseline abstained, abstention mismatch);
  - reference confidence (high, medium, low);
  - atomic result counts, per-column shown counts, row summaries, clear action
    and an actionable zero-result state.
- Added matrix URL state for mode, outcome, error category, reference confidence
  and selected cell. Reload and shared links restore controls and selection.
- Added keyboard navigation: Enter/Space selection plus ArrowLeft/ArrowRight
  within a row and ArrowUp/ArrowDown across documents.
- Added a read-only quality-comparison inspector:
  - baseline card with human-readable label, confidence, deterministic rationale
    and its candidate evidence set;
  - provisional-reference card with human-readable label, confidence,
    rationale and its reference evidence set;
  - baseline excerpt IDs, rule scores, quotes, locators and links back into the
    Day 3 Evidence browser;
  - reference quotes and locators; only exact matches to the frozen 77-excerpt
    catalog receive an excerpt link, while other reference citations remain
    explicitly outside that candidate window;
  - persistent non-human and non-accuracy boundary.
- Added matrix contract/browser tests without changing frozen v1.0 baseline,
  reference, excerpt, signal, overlay or backtest artifacts.
- Added no manual editing, LLM call, accuracy claim, chat or Day 5 workflow.

## Acceptance evidence

| Requirement | Evidence |
| --- | --- |
| 16×5 matrix | Browser QA finds 16 documents, 80 cell buttons, 6 table headers and exactly 5 cells per row |
| 24 exact agreements reconcile | Data test and browser QA both count 24 `Agreement` cells; field-level counts reconcile to the frozen evaluation summary |
| Error categories and confidence | State counts are 24/5/45/6; agreement, error-category, reference-confidence and combined filters return the computed expected sets |
| Persistent non-human warning | The warning band remains visible in all filter states and explicitly states “Comparison, not model accuracy”, non-human, non-independent gold and non-Alpha boundaries |
| Text plus icon state | Every cell has a text state, an SVG state icon and an aria-label; the legend defines all four states without relying on color |
| Cell opens both evidence sets | Selecting `BOC_MPR_20250129 · horizon` opens a conflict inspector with baseline `0–3 months` / reference `Over 12 months`, both rationales, both quotes and both locators |
| Evidence links are honest | All 100 baseline evidence items join to catalog excerpts; 31/88 reference items join by exact quote+locator; unmatched reference citations show quote/locator without an invented excerpt link |
| URL and keyboard behavior | Outcome/error/confidence/cell survive reload and a shared matrix deep link; Enter, ArrowRight and ArrowDown update selection, URL and focus |
| Empty state | Conflict + low reference confidence produces 0 cells, shows recovery text and clears back to all 80 cells |

## Validation

```text
python scripts/build_research_page_data.py   passed
python -m pytest -q                          120 passed
python scripts/qa_product_shell.py           passed
```

The browser report is
[v11_day04_signal_quality_matrix_qa.json](v11_day04_signal_quality_matrix_qa.json).

- 1440: table-row matrix layout; 1024, 768, 390, 375 and 812×375: labelled
  card-grid fallback.
- All six viewports render 16 matrix rows and 80 cells with the matrix mode URL.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum matrix, Documents, Evidence and inspector control height: **44px**.
- Documents, Evidence and Matrix screenshots are non-blank and match requested
  viewport dimensions.
- Existing Day 1 shell, Day 2 document library, Day 3 evidence browser,
  clipboard and reduced-motion checks still pass.
- Screenshots are generated locally under `tmp/qa-v11-day04/`.

## Boundary and residual risk

- 24/80 is exact label agreement between a deterministic baseline and an
  agent-assisted provisional reference. It is not accuracy, validation against
  independent human gold, statistical significance or Alpha.
- Reference evidence not present in the 77-excerpt candidate catalog is shown
  as a quote/locator without a fabricated excerpt ID or link.
- The matrix is read-only. Manual labels, reviewer identity, validation/export
  and an explicit independent-review gate remain Day 5.
- The site remains a static research prototype; `site/data.js` must be rebuilt
  when source/evaluation/reference artifacts change.
- QA is automated DOM/data/interaction/geometry/screenshot verification; it is
  not claimed as a human visual-design review.
- Timeline, overlay studio, interactive backtest, attribution, lineage, command
  search and presentation mode remain later approved days.

## Next workday

On the next approved working day, execute v1.1 Day 5 only: after recording a
new GitHub-first reference review, build the draft manual-review workspace with
reviewer identity, controlled labels, evidence selection, abstention,
validation and JSON export. It must never mark a provisional record as human
gold automatically; an explicit independent-review flag is required. Do not
add LLM calls or move into Day 6.
