# v1.1 Day 5 — Manual review draft workspace

**Date:** 2026-12-25  
**Status:** accepted  
**Scope:** local, single-browser draft manual review only

## GitHub-first reference

The required reference review was completed before UI implementation and is
recorded in
[v11_day05_github_reference.md](v11_day05_github_reference.md).

- Inspected snapshots: `dagster-io/dagster` (Apache-2.0),
  `HumanSignal/label-studio` (Apache-2.0), `doccano/doccano` (MIT) and
  `argilla-io/argilla` (Apache-2.0).
- Adopted: validation artifacts separate from frozen sources, task-focused
  review, controlled labels, explicit human response versus suggestions,
  local persistence and standardized JSON export.
- Rejected: accounts, cloud/Starter services, collaboration, ML backends,
  online learning, semantic search/AI feedback, auto-prefilling provisional
  labels, automatic human-gold promotion and Dagster pipeline orchestration.
- Paid APIs/services/data used: **0**. Third-party code/assets copied: **0**.
- No LLM call, annotation model, external storage or background job is added.

## Built

### Review workspace

- Added the third URL-addressable Evidence mode:
  - `#/evidence` — 77-excerpt browser;
  - `#/evidence?mode=matrix` — 16×5 quality matrix;
  - `#/evidence?mode=review&task=DOCUMENT%7CFIELD` — manual review draft.
- Added explicit reviewer identity and document/field task selection across all
  80 document-field tasks.
- The draft begins blank. Frozen baseline and provisional-reference labels are
  not copied into the form.
- Added field-specific controlled label enums from
  `document_annotation.schema.json`:
  - market stance: risk on / neutral / risk off / mixed;
  - inflation focus: above target / near target / below target / mixed;
  - rate direction: easing / hold / tightening / mixed;
  - risk appetite: increase / maintain / reduce / mixed;
  - horizon: 0–3 / 3–12 / over 12 months / mixed.
- Added an explicit abstention mode restricted to `unclear` or
  `not_mentioned`, plus a required reason.
- Added reviewer confidence (`high`, `medium`, `low`), rationale, optional
  notes and document-scoped evidence selection from the frozen 77-excerpt
  catalog.
- Specific labels require 1–3 excerpts. Abstention permits 0–3 excerpts, but
  always requires an abstention reason.
- Selected evidence is shown in both the form and the Review Context inspector,
  with excerpt ID, locator and quote preview.

### Local persistence and review gate

- Drafts auto-save into the namespaced
  `localStorage` key `documentSignalLab.manualReview.v1`.
- Drafts never write into committed or frozen project artifacts.
- Reload restores reviewer, controlled decision, evidence selection, notes,
  validation state and human-review declaration.
- If `localStorage` is unavailable, the UI warns that drafts only survive the
  current page session.
- The independent-review confirmation is unchecked by default.
- `Mark human reviewed` is a separate action. It is blocked unless:
  1. reviewer identity is present;
  2. the label is controlled and valid for the selected field/mode;
  3. confidence and rationale are complete;
  4. evidence and abstention rules pass;
  5. the explicit independent-review confirmation is checked.
- Marking stores a local `human_reviewed=true` and timestamp.
- Any subsequent edit to reviewer identity, label, confidence, abstention,
  rationale, evidence, notes or confirmation resets `human_reviewed=false` and
  clears `reviewed_at_utc`.

### Export contract

- Added
  [manual_review_export.schema.json](../schemas/manual_review_export.schema.json).
- `Export validated JSON` always re-runs validation and blocks incomplete
  drafts.
- Successful downloads produce:
  - human-reviewed export:
    `review_status=human_reviewed`, `human_reviewed=true`,
    `independent_review_confirmed=true` and a timestamp;
  - draft export:
    `review_status=draft`, `human_reviewed=false`, `reviewed_at_utc=null`;
  - abstention draft:
    `is_abstention=true`, `not_mentioned`, a reason and `evidence=[]`.
- Exports include selected excerpt IDs, locators, exact quotes and quote
  hashes, plus document source URL, source hash, manifest hash and frozen
  evidence-catalog version.
- Editing a previously human-reviewed draft and exporting again truthfully
  produces a `draft` artifact, not a human-reviewed artifact.

## Acceptance evidence

| Requirement | Evidence |
| --- | --- |
| Draft editor with reviewer identity | Reviewer identity, document/field selectors and the complete decision form are tested through browser interactions |
| Controlled labels | Browser checks exact market-stance and inflation-focus option sets after task switches; schema rejects a label from another field |
| Evidence selection | Browser selects three excerpts, rejects a fourth, then reduces to one; schema rejects a specific label with zero evidence |
| Abstention | UI restricts labels to `unclear`/`not_mentioned`, requires a reason, allows zero evidence and exports a schema-valid abstention draft |
| Local persistence | Reviewer, label, confidence, rationale, evidence and declaration survive a full page reload |
| Validation | Incomplete export is blocked with an error list; the UI validates before mark/export and the downloaded files pass JSON Schema 2020-12 |
| Explicit independent-review gate | Marking without the confirmation is blocked; validation alone leaves human count at 0; the separate Mark action succeeds only after the flag is checked |
| Editing resets human status | After human-reviewed export, changing rationale resets the badge to Local draft, human count to 0, `human_reviewed=false` and `reviewed_at_utc=null` |
| JSON export validates | Playwright downloads human-reviewed, post-edit draft and abstention-draft JSON files; all three validate against the new schema and reconcile expected content |
| Frozen/provisional boundary | Drafts start blank, the UI states provisional labels are not prefilled, and no frozen v1.0 artifact is written |

## Validation

```text
python scripts/build_research_page_data.py   passed
python -m pytest -q                          127 passed
python scripts/qa_product_shell.py           passed
```

The browser report is
[v11_day05_manual_review_qa.json](v11_day05_manual_review_qa.json).

- 1440, 1024, 768, 390, 375 and 812×375 all pass.
- Each viewport renders the review form, 5 document-scoped evidence options,
  the Review Context inspector and a locally reviewed draft fixture.
- Desktop/laptop/tablet/landscape use a 2-column form grid; 390 and 375 use
  one column.
- Page horizontal overflow: **0**; browser/console errors: **0**.
- Minimum review control/evidence-label height: **44px**.
- Documents, Evidence, Matrix and Review screenshots are non-blank and match
  all six requested viewport sizes.
- Existing Day 1–4 routes, document library, evidence browser, quality matrix,
  keyboard navigation, clipboard and reduced-motion checks still pass.
- QA downloads are generated locally under `tmp/qa-v11-day05/`.

## Boundary and residual risk

- Local drafts are not global human gold, not a multi-user review system and
  not an independent-annotation audit. Reviewer identity is self-declared.
- No account, authentication, approval role, backend, collaboration, merge,
  conflict resolution or audit log service is present.
- The independent-review confirmation is a reviewer attestation, not proof of
  independence. Exports preserve it as a declared flag rather than upgrading
  the reference globally.
- The UI intentionally does not prefill provisional labels. Users can inspect
  frozen source evidence, but the project still stores only local drafts until
  a human explicitly exports them.
- JSON Schema validation checks structure and controlled values, not the
  semantic quality of a reviewer's rationale.
- The site remains a static paper-research prototype. QA is automated
  DOM/data/interaction/geometry/schema/screenshot verification, not a claimed
  human visual-design review or real analyst annotation study.
- Point-in-time timeline, overlay studio, interactive backtest, attribution,
  lineage, command search and presentation mode remain later approved days.

## Next workday

On the next approved working day, execute v1.1 Day 6 only: after a new
GitHub-first reference review, build the 23-month point-in-time signal
timeline with cutoff, 120-day staleness, candidate documents, five aggregated
fields, support and disagreement details. Re-derive every row and visibly
distinguish stale and low-support months. Do not add overlay editing or Day 7
features.
