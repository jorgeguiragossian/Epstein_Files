# Wave 13 bounded OCR assessment — December 20, 2026

All five acquisition-flagged files have indexed source-bound OCR assessments: **seven source pages / twelve local attempts**, using Windows.Media.Ocr en-US on PDFium scale-3 renders. Source PDFs and native extraction remain unchanged. No correction, provisional literal transcription, primary date, verified financial value, transaction or identity is promoted. This is same-assistant recognition assessment, not independent authentication.

| Document | Source pages | Attempts | Outcome |
|---|---|---:|---|
| EFTA01262791 | 7 | 3 | Full page and two date crops fail to reliably recognize the stamped month or crossed-out printed date; form-version marker also misread. |
| EFTA01280448 | 1–2 | 3 | Front handwriting largely omitted; reverse remains unrecognized after a 270-degree clockwise rotation makes it horizontal. |
| EFTA01282042 | 1 | 3 | Full page and two crops fail to recover handwritten signing date/signature; printed certification text is corrupted. |
| EFTA01285837 | 1–2 | 2 | OCR detaches table columns, loses rows and misreads digits/decimal punctuation. |
| EFTA01288148 | 1 | 1 | Numeric balances and reporting-period text remain errorful; debit/credit/balance structure is not reconstructed. |

The first court crop clipped the target date line, and the first tax-form crop fell below the signing row. Both are retained as limited attempts; tighter source-inspected crops were added without overwriting evidence and still failed. Each attempt records its rotation, crop coordinates, source-page number, image/result fingerprints, engine and output measurements. The private attempt plan pins the pre-assessment PDF/native hashes. Native recognition errors and missing handwriting remain explicit; high native text volume does not establish accuracy.

Date roles await separate adjudication: application versus order signing/stamp and template revision; cheque face versus settlement; tax-form revision versus signing; statement reporting period, balance as-of day and transaction row. Redacted identifiers remain unavailable. No row-level money-flow or relationship claims follow from this assessment.

All five `ocr-review-<file_id>.json` manifests and `ocr-review-index.json` are Git-tracked. The existing OCR validator checks complete source/native/page/image/result chains, and the indexed loader validates pinned manifests and exact required-file coverage. All seven page fingerprints match acquisition evidence. Raw renders, OCR results, attempt plan and five empty editorial layers remain ignored/private. No external OCR or live AI service used.

Private R2 snapshot: `data/archive/manifest-2026-12-20-wave-13-ocr.json`, **52 files / 6,940,898 bytes**. Every unique object restored temporarily and SHA-256 checked; remote manifest matched byte-for-byte and local inventory revalidated. Pinned receipt: `data/archive/verification-2026-12-20-wave-13-ocr.json`. Originals retained.

The public site remains **210 PDFs / 2,953 pages**, 79 dated / 71 uncertain / 60 unreviewed. No deployment for this assessment-only milestone. Next: integrate these five documents with preserved native text and scoped quality/OCR findings, verify prior-data preservation and static/API parity, then publish. Primary-date and reporting-period review follow separately. Fifteen phase-02 documents acquired, ten integrated and ten still unacquired.
