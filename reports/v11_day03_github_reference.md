# v1.1 Day 3 GitHub reference review

**Date:** 2026-12-23  
**Scope:** searchable evidence browser and read-only quote/source inspector only

## Search performed before implementation

GitHub public repository searches:

1. `document intelligence audit dashboard stars:>100`
2. `evidence browser citations documents stars:>100`
3. `document annotation review open source stars:>500`
4. `FinRAG`

The first three narrowly star-filtered queries returned no result, so the
shortlist was checked directly through GitHub repository metadata and READMEs.
The `FinRAG` query returned multiple finance RAG projects; it was used as the
planned anti-reference rather than as an implementation source.

## Repository snapshots

| Repository | Stars | Last update snapshot | License | Observation |
| --- | ---: | --- | --- | --- |
| [dagster-io/dagster](https://github.com/dagster-io/dagster) | 16,580 | 2026-12-23 | Apache-2.0 | Asset catalog with lineage, observability, diagnostics, metadata and data-quality issues |
| [HumanSignal/label-studio](https://github.com/HumanSignal/label-studio) | 28,912 | 2026-12-22 | Apache-2.0 | Task-focused annotation stream and detail workspace with standardized output |
| [docling-project/docling](https://github.com/docling-project/docling) | 72,313 | 2026-12-23 | MIT | Document processing with PDF layout, reading order, table structure and explicit OCR support |
| [AI4Finance-Foundation/FinRAG](https://github.com/AI4Finance-Foundation/FinRAG) | 66 | 2026-12-13 | Apache-2.0 | Financial retrieval-augmented generation; answer/chat-first product pattern, used only as an anti-reference |

## Adopted patterns

- **Dagster asset catalog:** separate the artifact being inspected from its
  lineage, status and metadata. The Evidence workspace therefore keeps the
  excerpt list, document/block traceability, extraction status and review
  boundary visible as different information layers.
- **Label Studio task focus:** use a compact task stream plus one focused detail
  surface. Selecting an excerpt opens a read-only quote/source inspector with
  its complete locator chain rather than forcing the user to scan every row.
- **Label Studio review semantics:** keep keyboard selection visible and
  preserve the task context when the detail panel changes. Day 3 remains
  read-only; editing and reviewer identity are deliberately left for Day 5.
- **Docling locator discipline:** treat document format, parser route, section,
  page, block and character offsets as first-class provenance. The interface
  must surface the existing stored locator instead of inventing a new citation.
- **Existing product direction:** keep the established light institutional
  workbench, dense labelled controls, 44px targets, URL state and responsive
  card fallback from Days 1–2.

## Rejected patterns

- **FinRAG / chat-first RAG:** no chat box, question bar, embedding/vector
  retrieval interface, generated answer, LLM summary or free-form assistant
  layer. The narrow job is to inspect stored evidence, not synthesize advice.
- **Answer-first citation UX:** citations only appearing after a generated
  response would obscure the actual source and are not suitable for an audit
  product.
- **Label Studio write workflow:** no label editing, bulk annotation,
  multi-user assignment, online learning or JSON export in Day 3; those belong
  to the approved Day 5 scope and require explicit review semantics.
- **Dagster orchestration surface:** no pipeline DAG editor, job configuration,
  run scheduling or infrastructure controls.
- **Docling OCR/VLM pipeline:** the frozen set already has HTML blocks and PDF
  text layers; Day 3 does not add OCR, multimodal inference or parser changes.
- Copying third-party code, icons, assets, visual branding or AGPL/unclear
  license implementation.

## Cost and license gate

- Paid services/APIs used: **none**.
- Paid market data used: **none**.
- Third-party code/assets copied: **none**.
- Implemented with the existing MIT project's original HTML/CSS/JavaScript.
- All inspected candidates are concept references; no source code was copied.
  OpenBB remains excluded from implementation reuse because its GitHub license
  snapshot is `NOASSERTION`.
