# Day 3 parser coverage

**Generated:** 2026-12-01  
**Audit manifest:** `data_sources/text_extraction_manifest.json`  
**Extractor config:** `configs/extractors_v1.json`

## Scope

Day 3 extracts readable text and block-level locators from all 16 frozen public
documents. It does not classify any of the five investment-signal fields, call an
LLM or run a backtest.

- 14 HTML documents use BeautifulSoup's built-in HTML parser.
- 2 PDF documents use `pypdf`.
- OCR was not run.
- Full text and block-level extracts remain in gitignored `data/processed/`.
- The committed audit stores hashes and metrics, not full report content.

## Coverage

| Measure | Result |
| --- | ---: |
| Documents processed | 16 |
| Structural checks passed | 16 |
| Documents requiring review | 0 |
| HTML documents | 14 |
| PDF documents | 2 |
| Total extracted characters | 1,112,300 |
| HTML characters | 772,253 |
| PDF characters | 340,047 |
| Extracted blocks | 1,922 |
| Detected HTML headings | 407 |
| Minimum block locator coverage | 100% |
| PDF pages with text | 148 / 158 |
| PDF pages without text | 10 |

The 10 text-free PDF pages are cover, divider or otherwise image-only pages.
Both documents have at least 93% text-bearing pages overall, so the document
route remains `pdf_text_layer`; no full-document OCR fallback is warranted.

## Locator design

- HTML locator: selected content container, heading path and block number.
- PDF locator: page number and paragraph block number.
- Every extracted block has a unique block ID and a non-empty locator.
- Text and block artifacts carry their own SHA-256 values in the audit manifest.

Example locator forms:

```text
html:div.section > Overview > Chart 3 > block 31
pdf:page 1, block 1
```

## Document coverage

| Document | Format | Characters | Blocks | Headings / text pages | Status |
| --- | --- | ---: | ---: | ---: | --- |
| FED_FOMC_20250129 | HTML | 2,208 | 10 | 1 | Pass |
| FED_MPR_20250620 | PDF | 167,066 | 76 | 75 text pages | Pass |
| FED_FOMC_20260429 | HTML | 2,360 | 10 | 1 | Pass |
| FED_MPR_20260710 | PDF | 172,981 | 74 | 73 text pages | Pass |
| ECB_FSR_202505 | HTML | 172,248 | 390 | 82 | Pass |
| ECB_FSR_202511 | HTML | 186,892 | 396 | 81 | Pass |
| ECB_FSR_202605 | HTML | 181,562 | 392 | 82 | Pass |
| ECB_FSR_202611 | HTML | 196,473 | 401 | 83 | Pass |
| BOC_MPR_20250129 | HTML | 4,690 | 24 | 9 | Pass |
| BOC_MPR_20250416 | HTML | 2,626 | 27 | 16 | Pass |
| BOC_MPR_20251029 | HTML | 2,825 | 28 | 16 | Pass |
| BOC_MPR_20260429 | HTML | 3,238 | 31 | 18 | Pass |
| RBA_MPD_20250708 | HTML | 4,943 | 18 | 6 | Pass |
| RBA_MPD_20250930 | HTML | 4,673 | 18 | 6 | Pass |
| RBA_MPD_20260203 | HTML | 3,443 | 14 | 3 | Pass |
| RBA_MPD_20260811 | HTML | 4,072 | 13 | 3 | Pass |

## Provenance

- Source manifest SHA-256:
  `1e2d8d4d4789e13cb26a1e3c75ea2eaf794fdaa793b62e4cb3ce71c3e694d871`.
- Extractor config SHA-256:
  `2a295c9da14f6a62c5c04a78789351377b75bb3d40bf892968b9ecbb71d30bdf`.
- Every extraction rechecks its frozen source SHA-256 before parsing.

## Limitations

- Section heading quality varies by publisher.
- PDF page boundaries are retained, but heading semantics are not reconstructed;
  page-level locators are the primary PDF evidence pointer.
- Repetitive chart source notes are retained in the local extracts and flagged
  through a duplicate ratio rather than silently removed.
- Passing structural checks does not establish that a later field label is
  correct. That requires human annotation and the Day 5-7 evaluation stage.
