# v1.1 Day 2 — Document library

**Date:** 2026-12-22  
**Status:** accepted  
**Scope:** read-only 16-document library and source inspector

## GitHub-first reference

The Day 2 review was completed before UI implementation and is recorded in
[v11_day02_github_reference.md](v11_day02_github_reference.md).

- Inspected snapshots: `sadmann7/tablecn`,
  `openstatusHQ/data-table-filters`, `apache/superset`,
  `actualbudget/actual` and `openbq-org/OpenBB`.
- Adopted: URL-backed filter/sort/selection state, visible column sorting,
  atomic result count, labelled mobile cards, row-detail inspector and an
  actionable empty state.
- Rejected: spreadsheet cell editing, real-time collaboration, natural-language
  filtering/MCP features, pagination for 16 rows and any copied branding or
  unclear-license code.
- Paid services/APIs used: **0**. Third-party code/assets copied: **0**.

## Built

- Generated the full document collection into `site/data.js` directly from
  `data_sources/manifest.json`; block counts, parser, character counts and
  locator coverage come from `data_sources/text_extraction_manifest.json`.
- Replaced the Documents placeholder with an implemented library workspace:
  - four summary metrics;
  - search over document title, ID, publisher, family, format, text route,
    status and publication date;
  - combinable publisher, format, text-route, year and status filters;
  - clear-filter actions in the toolbar and zero-result state;
  - ascending/descending sorting by all eight table columns;
  - visible sort field and direction controls in the card layout below 1180px;
  - URL state for search, filters, sort, direction and selected document;
  - row selection by pointer and keyboard with focus preservation;
  - responsive labelled cards below 1180px instead of page-level overflow.
- Added a Source Inspector that replaces generic context for the selected
  document and shows:
  - title, document ID, publisher, family and freeze status;
  - publication date/timezone and conservative UTC availability;
  - format, pages, MIME type, text route, parser and extraction status;
  - located block count, coverage, character count and file size;
  - availability basis, raw-distribution boundary and full SHA-256;
  - manifest direct URL and distinct publisher landing page.
- No LLM call, chat UI, evidence-browser feature, overlay edit or backtest
  change was added.

## Acceptance evidence

| Requirement | Evidence |
| --- | --- |
| All 16 documents visible | Browser QA sees 16 rows; unit test reconciles every row ID with the manifest and extraction manifest |
| Source metadata matches manifest | Playwright checks title, publisher, publication date, availability, format, text route, block count and status for every row; inspector URL and SHA are checked for a selected PDF |
| Search and filters work | Search `fomc` returns 2; combined Fed + PDF + PDF text layer + 2026 returns `FED_MPR_20260710` |
| Sort works | Desktop headers sort block count descending then ascending with `aria-sort`; card layout uses its sort field and direction toggle and verifies the row order |
| URL state works | Combined filters and selected document survive reload; a shared ECB 2025 deep link restores two rows, ascending block sort, controls and inspector |
| Row selection opens inspector | Pointer and keyboard selection update `doc=` in the URL, open the inspector and retain keyboard focus |
| Empty state works | Impossible query shows `0 of 16 documents` and recovery copy; clear action restores all 16 rows |
| Responsive use | Six required viewports pass with zero page overflow and 44px minimum document/inspector touch targets |

## Validation

```text
python scripts/build_research_page_data.py   passed
python -m pytest -q                          108 passed
python scripts/qa_product_shell.py           passed
```

The browser report is
[v11_day02_document_library_qa.json](v11_day02_document_library_qa.json).

- 1440: table layout, 16 rows, 44px touch targets, inspector visible.
- 1024, 768, 390, 375 and 812×375: labelled-card layout, 16 rows, 44px touch
  targets, inspector available, zero horizontal overflow.
- Browser page errors and console errors: **0**.
- Reduced-motion emulation and the existing seven-route shell checks still pass.
- Screenshots are generated locally under `tmp/qa-v11-day02/`.

## Boundary and residual risk

- The library is a metadata/product layer over the frozen v1.0 public-source
  set. It does not change annotations, monthly signals, overlay requests,
  backtest results or the legacy report.
- The site remains a static local product prototype. `site/data.js` must be
  regenerated if the source or extraction manifest changes.
- QA is automated DOM, interaction, geometry, accessibility-state and
  non-blank-screenshot verification; it is not claimed as a human visual-design
  review.
- Evidence excerpts, field comparison, manual review, timeline, overlay studio,
  backtest charting, lineage and command search remain later approved days.

## Next workday

On the next approved working day, execute v1.1 Day 3 only: after a new
GitHub-first reference review, build the searchable 77-excerpt evidence browser
with document/field/date/confidence filters, locator details and a quote/source
inspector. Do not add chat or move into Day 4/5.
