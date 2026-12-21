# v1.1 Day 1 GitHub reference review

**Date:** 2026-12-21  
**Scope:** product shell, navigation and route behavior only

## Search performed before implementation

GitHub public repository search queries:

1. `financial dashboard sidebar navigation`
2. `investment research workspace dashboard`
3. `finance app navigation reports portfolio`

The generic queries returned mostly very small, unlicensed demo projects, so
they were not treated as maturity evidence.

Known active products were then checked directly:

| Repository | Snapshot | License | Observation |
| --- | --- | --- | --- |
| [actualbudget/actual](https://github.com/actualbudget/actual) | 30,963 stars; active 2026-12-21 | MIT | Local-first TypeScript finance app with persistent desktop shell and separate budget/report workflows |
| [ghostfolio/ghostfolio](https://github.com/ghostfolio/ghostfolio) | 9,888 stars; active 2026-12-20 | AGPL-3.0 | Mature multi-view wealth-management application; used as visual/IA reference only |
| [maybe-finance/maybe](https://github.com/maybe-finance/maybe) | 54,151 stars; repository says no longer actively maintained | AGPL-3.0 | Strong finance-product presentation, but stale maintenance is a reason not to model architecture on it |
| [openbq-org/OpenBB](https://github.com/openbq-org/OpenBB) | 76,680 stars; active 2026-12-21 | NOASSERTION in GitHub | Workspace-oriented platform with governance and audit vocabulary; concepts only |

## Adopted patterns

- persistent product shell rather than campaign page;
- one primary navigation system;
- explicit workspace title, current state and snapshot status;
- separate work areas for different research jobs;
- stable URL/hash routes and direct deep links;
- contextual inspector for provenance and current scope;
- visible `provisional`, `public only`, `no live PnL` guardrails;
- mobile off-canvas navigation with focus-safe closed state;
- 44px minimum interactive height.

## Rejected patterns

- copying AGPL implementation or assets from Ghostfolio/Maybe;
- relying on a maintenance-abandoned project;
- copying OpenBB branding, screens, or licensing-unclear source;
- implementing a fake search box before Day 12;
- presenting scaffolded workspaces as completed features.

## Cost and license gate

- Paid services/APIs used: **none**.
- Paid market data used: **none**.
- Third-party code/assets copied: **none**.
- Implementation is original HTML/CSS/JavaScript using the existing MIT project.

