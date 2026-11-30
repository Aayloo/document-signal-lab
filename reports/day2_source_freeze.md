# Day 2 source freeze

**Frozen:** 2026-11-30  
**Manifest:** `data_sources/manifest.json`  
**Source configuration:** `configs/sources_v1.json`

## Scope

- 16 official public documents.
- Publication range: 2025-01-29 through 2026-11-18.
- Four publishers: Federal Reserve, ECB, Bank of Canada and RBA.
- Four document families: central-bank policy statement, central-bank report,
  central-bank macro report and financial-stability report.
- 14 HTML pages and 2 PDFs.
- Both PDFs passed the sampled text-layer check; no OCR is scheduled for them.
- Raw sources remain under gitignored `data/raw/` and are not redistributed.

## Availability rule

The pages expose publication dates but no uniformly reliable intraday timestamp.
Every availability value therefore uses the **first midnight after publication
in the publisher's timezone**, converted to UTC. This is deliberately
conservative: no document can enter a monthly signal before it was actually
available, even though the resulting signal may be delayed relative to a known
intraday release.

## Frozen documents

| ID | Publisher | Published | Consumer availability (UTC) | Format |
| --- | --- | --- | --- | --- |
| FED_FOMC_20250129 | Federal Reserve | 2025-01-29 | 2025-01-30 05:00 | HTML |
| FED_MPR_20250620 | Federal Reserve | 2025-06-20 | 2025-06-21 04:00 | PDF |
| FED_FOMC_20260429 | Federal Reserve | 2026-04-29 | 2026-04-30 04:00 | HTML |
| FED_MPR_20260710 | Federal Reserve | 2026-07-10 | 2026-07-11 04:00 | PDF |
| ECB_FSR_202505 | ECB | 2025-05-21 | 2025-05-21 22:00 | HTML |
| ECB_FSR_202511 | ECB | 2025-11-26 | 2025-11-26 23:00 | HTML |
| ECB_FSR_202605 | ECB | 2026-05-27 | 2026-05-27 22:00 | HTML |
| ECB_FSR_202611 | ECB | 2026-11-18 | 2026-11-18 23:00 | HTML |
| BOC_MPR_20250129 | Bank of Canada | 2025-01-29 | 2025-01-30 05:00 | HTML |
| BOC_MPR_20250416 | Bank of Canada | 2025-04-16 | 2025-04-17 04:00 | HTML |
| BOC_MPR_20251029 | Bank of Canada | 2025-10-29 | 2025-10-30 04:00 | HTML |
| BOC_MPR_20260429 | Bank of Canada | 2026-04-29 | 2026-04-30 04:00 | HTML |
| RBA_MPD_20250708 | RBA | 2025-07-08 | 2025-07-08 14:00 | HTML |
| RBA_MPD_20250930 | RBA | 2025-09-30 | 2025-09-30 14:00 | HTML |
| RBA_MPD_20260203 | RBA | 2026-02-03 | 2026-02-03 13:00 | HTML |
| RBA_MPD_20260811 | RBA | 2026-08-11 | 2026-08-11 14:00 | HTML |

## Integrity summary

- Total local source bytes: 7,046,652.
- Source-config SHA-256:
  `dd97a60ccbc95e2b90ee6aa8124da15ebc56f8fbc4d116cad492d0202bf3af67`.
- Every direct URL and every document ID is unique.
- Every entry has a 200 response, non-zero byte count and a 64-character SHA-256.
- Field extraction remains explicitly `not_started_day2_scope`.

