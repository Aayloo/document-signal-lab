# v1.1 Day 2 GitHub reference review

**Date:** 2026-12-22  
**Scope:** searchable, sortable and filterable document library only

## Search performed before implementation

GitHub public repository searches:

1. `financial dashboard data table filters stars:>1000`
2. `open source finance research workbench document table stars:>100`
3. `data table filters stars:>1000` (refined after the first two queries returned
   too few finance-specific matches)

The shortlist was then inspected directly. README feature descriptions and the
GitHub repository metadata were used as interaction references; no source code
or visual assets were copied.

## Repository snapshots

| Repository | Stars | Last update snapshot | License | Relevant observation |
| --- | ---: | --- | --- | --- |
| [sadmann7/tablecn](https://github.com/sadmann7/tablecn) | 6,405 | 2026-12-20 | MIT | Mature data-table demo with sortable/filterable columns, column controls and a separate editing grid |
| [openstatusHQ/data-table-filters](https://github.com/openstatusHQ/data-table-filters) | 2,297 | 2026-12-15 | MIT | Explicitly separates filter state, row-detail sheet and table rendering; supports URL-backed state |
| [apache/superset](https://github.com/apache/superset) | 76,058 | 2026-12-22 | Apache-2.0 | Established exploration workspace with a compact control bar, result context and slice/dice workflow |
| [actualbudget/actual](https://github.com/actualbudget/actual) | 30,976 | 2026-12-22 | MIT | Local-first finance workbench with consistent navigation, dense operational data and restrained status language |
| [openbq-org/OpenBB](https://github.com/openbq-org/OpenBB) | 76,739 | 2026-12-22 | NOASSERTION in GitHub | Workspace-oriented finance product; used for information-architecture context only because the repository license is not clear |

## Adopted patterns

- keep filter, sort and selected-row state in the URL so a filtered source view
  survives reload and can be shared;
- use one compact toolbar above the table, with visible labels rather than
  ambiguous icon-only controls;
- make every column header an accessible sort control with an explicit
  ascending/descending state;
- show an atomic result count and current sort context;
- open row provenance in a dedicated detail inspector instead of forcing users
  to scan the row for hashes and availability basis;
- provide an empty state that explains what to change and includes a direct
  reset action;
- collapse the table into labelled cards on narrow screens, avoiding page-level
  horizontal overflow.

## Rejected patterns

- spreadsheet paste validation, cell editing and collaboration features from
  tablecn: this library is a read-only frozen-source registry with 16 rows;
- natural-language filtering or MCP/AI tool surfaces from
  data-table-filters: outside the approved Day 2 job and against the
  no-chat/no-agent-branding boundary;
- infinite scroll or pagination: premature for a complete 16-document library;
- copying Superset dashboard builders, charts or branding: the Day 2 job is a
  compact document registry, not a BI builder;
- using OpenBB source or assets because its GitHub license snapshot is
  `NOASSERTION`; only the general workspace pattern was considered;
- adding a global command palette before Day 12.

## Cost and license gate

- Paid services/APIs used: **none**.
- Paid market data used: **none**.
- Third-party code/assets copied: **none**.
- Implementation is original HTML/CSS/JavaScript using the existing MIT project.
- AGPL/unclear-license code copied: **none**.
