# Site

`index.html` is the v1.1 product workspace shell. `legacy-v1.html` preserves the
v1.0 presentation report delivered on Day 14.

Both pages read `data.js`, which is generated from versioned artifacts by:

```bash
python scripts/build_research_page_data.py
```

Open `index.html` directly or serve this directory. The page makes no network
requests and has no external dependencies.

The page includes an interactive overlay-month detail panel, cumulative NAV
chart, monthly data table, attribution comparison and explicit limitation
section. Browser QA covers 1440, 1024, 768, 390, 375 and 812×375 viewports.

The workspace is a paper-research product prototype. It is not a live trading
product, not investment advice and not a job-performance claim.

