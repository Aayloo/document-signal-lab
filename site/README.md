# Site

`index.html` is the presentation-ready, light editorial research page. It reads
`data.js`, which is generated from versioned artifacts by:

```bash
python scripts/build_research_page_data.py
```

Open `index.html` directly or serve this directory. The page makes no network
requests and has no external dependencies.

The page includes an interactive overlay-month detail panel, cumulative NAV
chart, monthly data table, attribution comparison and explicit limitation
section. Browser QA covers 1440, 1024, 768, 390, 375 and 812×375 viewports.

The page is a paper-research presentation artifact. It is not a live trading
product, not investment advice and not a job-performance claim.

