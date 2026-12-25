# v1.1 Day 5 GitHub reference review

**Date:** 2026-12-25  
**Scope:** local draft manual-review workspace only

## Search performed before implementation

GitHub public repository searches:

1. `human annotation review open source stars:>500`
2. `data annotation validation export open source stars:>500`
3. `review queue approval workflow open source stars:>500`
4. `text annotation labels export stars:>500`

The four star-filtered queries returned no result, so relevant active projects
were checked directly through GitHub metadata and READMEs.

## Repository snapshots

| Repository | Stars | Last update snapshot | License | Observation |
| --- | ---: | --- | --- | --- |
| [dagster-io/dagster](https://github.com/dagster-io/dagster) | 16,586 | 2026-12-25 | Apache-2.0 | Asset lineage, observability, metadata and validation artifacts; useful for a review artifact separate from the frozen source |
| [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) | 28,925 | 2026-12-25 | Apache-2.0 | Task-oriented human labeling with configurable label schemas and standardized export |
| [doccano/doccano](https://github.com/doccano/doccano) | 10,834 | 2026-12-23 | MIT | Human text annotation with project-specific labels, controlled input and dataset export |
| [argilla-io/argilla](https://github.com/argilla-io/argilla) | 5,251 | 2026-12-24 | Apache-2.0 | Human feedback and curation workflow; README states original authors moved on and only bug fixes/patches are planned |

## Adopted patterns

- **Dagster validation-artifact separation:** keep manual review as a new
  draft/export artifact that references frozen documents and excerpts rather
  than mutating baseline/reference files.
- **Label Studio task focus:** one explicit task (document + field), a focused
  work form and a clear draft/export boundary. Reviewer identity is an explicit
  input rather than inferred from the browser.
- **Label Studio/doccano controlled labels:** each field exposes only the enum
  from the existing document-annotation contract; evidence selection uses the
  stored excerpt catalog and exact locators.
- **Argilla suggestion versus human answer:** the provisional reference is
  context, not a human answer. The draft starts blank and can only become
  human-reviewed after the reviewer confirms independence and completes
  validation.
- **Standardized export:** export a versioned JSON artifact containing the
  reviewer declaration, field decision, selected evidence, abstention state,
  validation status and provenance. Local drafts persist under a namespaced
  localStorage key and never write into frozen project artifacts.

## Rejected patterns

- Label Studio Cloud/Starter, accounts, multi-user assignment, ML backends,
  online learning and model retraining: no account, backend or paid service is
  needed for a local public-data prototype.
- Doccano collaboration, user/role administration and server-backed projects:
  outside the single-browser Day 5 scope.
- Argilla model feedback, AI suggestions, semantic search and long-term
  maintenance assumptions: Day 5 must not provide AI suggestions, and the
  project README reports reduced maintenance.
- Dagster orchestration, run launching, scheduling and pipeline configuration:
  only the validation/review artifact concept is relevant.
- Automatically prefilling a provisional label, auto-checking the
  independent-review box or exporting silently as human gold.
- Copying third-party code, icons, screenshots or brand assets.

## Cost and license gate

- Paid services/APIs used: **none**.
- Paid market data used: **none**.
- Third-party code/assets copied: **none**.
- Inspected licenses are Apache-2.0 or MIT; all remain concept references.
- Implementation uses the existing MIT project's original HTML/CSS/JavaScript.
- No LLM call, annotation model, account or external storage is added.
