# Wave 13 acquisition — December 20, 2026

Five frozen phase-02 dataset 10 PDFs were downloaded by the user through normal browser access. Expected filenames, PDF signatures, file/wave/whole-plan/cache limits and copied SHA-256 hashes were checked. Sources total **1,533,301 bytes / 17 pages**; native extraction succeeded for all five with a 120-second/file ceiling. One page is low-text. Native header detection and the email parser both find zero occurrences. Response headers were not captured. Original Downloads files remain untouched.

| Document | Pages | Visual acquisition scope | Main limitation |
|---|---:|---|---|
| EFTA01262791 | 7 | 1, 4, 5, 7 | Application/order date roles; damaged final date-stamp recognition. |
| EFTA01280448 | 2 | 1–2 | Cheque handwriting poorly extracted; rotated reverse endorsement mostly omitted. |
| EFTA01282042 | 1 | 1 | Handwritten date missing; template revision and signing date distinct. |
| EFTA01285837 | 4 | 1–4 | Flattened statement columns and numeric recognition errors. |
| EFTA01288148 | 3 | 1–3 | Misread balance digits and table recognition errors. |

Bounded PDFium/native UTF-8 comparison covers **14 of 17 pages**. All five documents require focused source-assisted OCR/layout assessment before numeric/date-role interpretation. Zero low-text pages in a file does not establish extraction quality. No replacement text, primary date, verified transaction/balance, relationship, signature authentication or inferred redacted identity is accepted. The application/order has four sampled pages, not complete content review. Financial files were inspected for recognition quality, not independent transaction verification. Exact scope, source hashes and native page fingerprints are in `quality-review.json`.

Private R2 acquisition snapshot covers all **16 batch files / 1,626,861 bytes**. Every unique object was restored temporarily and SHA-256 checked; remote manifest matched byte-for-byte and the local inventory was revalidated. Manifest/receipt: `data/archive/manifest-2026-12-20-wave-13.json` and `verification-2026-12-20-wave-13.json`. Source/native/parser caches remain ignored/private; acquisition metadata is tracked in GitHub. No original evidence removed. This acquisition-only milestone does not require a Pages deployment.

Totals: **215 acquired**, **210 publicly integrated / 2,953 public pages**. Public date counts remain 79 dated / 71 uncertain / 60 unreviewed. Phase 02 has fifteen acquired, ten integrated and ten unacquired; source bytes across its acquired batches total 9,407,560. Active project evidence remains below the 2 GiB cache budget.

Next: bounded local OCR/layout assessment of the court order date area, cheque front/rotated back, tax-form signature/date region and representative bank-statement tables. Keep application/order/form-revision, signing, reporting-period, as-of and transaction dates distinct. Back up the new assessment evidence before separately validated integration and primary-date review.
