# Source collection policy

The manifest now contains **16 frozen public documents** selected before any
market-result review. Raw files remain local and gitignored; versioned metadata
contains URLs, hashes, formats and conservative availability timestamps.

## Freeze checklist

1. Confirm public access and that the source is not paid, leaked, or restricted.
2. Record publisher, exact title, direct HTTPS URL, publication date/time,
   source timezone and an explicit UTC availability timestamp.
3. Record whether the document is HTML or PDF and whether the PDF has a text
   layer. Do not OCR before checking the parser.
4. Record SHA-256, byte count, access timestamp and local-copy status.
5. Record only short evidence locators and excerpts in versioned artifacts.
6. Reject any document if availability before the decision cutoff cannot be
   established.

## Copyright handling

Do not commit full third-party PDFs, report bundles, or market-data dumps unless
the source explicitly permits redistribution. The public demo can point to the
publisher and show short quotations for research and verification.

## Reproduce

```bash
python scripts/freeze_sources.py
```

The script verifies a 200 response, downloads missing files, hashes every file,
detects whether sampled PDF pages contain extractable text, and rewrites
`data_sources/manifest.json`. Re-running it against the retained local files
still verifies their hashes and does not require a new network call.

