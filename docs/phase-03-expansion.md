# Coverage audit and third expansion — December 20, 2026

The offline audit matches the published bundle to all 225 registered source selections and verifies the registry's pinned evidence. All 25 phase-02 selections are acquired, integrated and primary-date reviewed. The current pilot is **225 PDFs / 2,992 pages; 88 dated / 77 uncertain / 60 unreviewed**. Date review does not establish complete content review or source authentication. Correspondence remains 232 occurrences / 158 scoped reviews / 88 lossless body partitions, with no verified unique-message or contact rankings.

| Dataset | Historical observed PDF URL pairs | Published PDFs | Published pages | Dates still unreviewed |
|---|---:|---:|---:|---:|
| 1 | 3,147 | 17 | 17 | 7 |
| 2 | 565 | 17 | 18 | 7 |
| 3 | 76 | 17 | 509 | 7 |
| 4 | 151 | 17 | 337 | 4 |
| 5 | 118 | 17 | 17 | 7 |
| 6 | 13 | 13 | 487 | 6 |
| 7 | 17 | 17 | 660 | 9 |
| 8 | 10,595 | 22 | 152 | 2 |
| 9 | 3,023 | 22 | 256 | 2 |
| 10 | 3,050 | 22 | 121 | 5 |
| 11 | 3,050 | 22 | 40 | 0 |
| 12 | 175 | 22 | 378 | 4 |

Datasets 6 and 7 cover all PDF URLs in the stored snapshot, not a verified current complete release. The historical catalog contains **24,447 dataset/URL pairs: 23,980 PDFs and 467 other-format pairs**. There are **23,755 observed PDF pairs not integrated**. These are URL-level counts, not unique-content counts. Observations end November 7, 2026; the current full release total and current availability remain unknown. Datasets 9/10/11 have only listing pages 0–60 observed, with page 61 next unobserved. Other datasets' advertised pages were observed historically. No fresh DOJ, browser, file GET/HEAD or remote R2 inventory check was performed for this audit.

Machine-readable evidence is frozen in `data/pilot/2026-12-20-phase-03/coverage-audit.json`, including public-bundle, registry, catalog/provenance and phase-02 hashes, per-dataset date/correspondence coverage and local-cache bytes. Original historical catalog and previous selections are unchanged. The 60-date-review backlog remains visible and is not relabeled reviewed by this plan. A separate backlog pass can proceed without acquiring additional source PDFs.

## Bounded next acquisition plan

`selection.json` freezes **25 new observed PDF URLs**, five each from datasets 8–12, with exact stored listing provenance. All 225 published URLs are excluded using pinned original/registered selections. Five evenly spaced positions in each remaining observed pool provide deterministic non-random coverage; this is not representative sampling. No file size, page count, topic, date or identity is predicted from filenames. Availability must be checked through normal browser access. No downloads or content processing performed.

Start with the five dataset 11 entries in `first-wave.json`:

| PDF | Historical zero-based listing page |
|---|---:|
| EFTA02212889 | 0 |
| EFTA02214100 | 15 |
| EFTA02215608 | 30 |
| EFTA02217059 | 45 |
| EFTA02218277 | 60 |

Dataset 11's existing 22 PDFs total 40 pages and supply correspondence review material. This is an observed workload signal, not a prediction of the next files. Measure each five-file wave before continuing the remaining twenty. Keep the original limits: 64 MiB/file, 128 MiB/wave, 512 MiB/whole plan, 120-second native extraction/file, 2 GiB active evidence cache and 1 GiB free-disk reserve. Stop/defer on budget or access problems; do not silently replace frozen selections. No paid OCR/live AI is enabled.

Acquire by normal browser, verify signatures/sizes/copied hashes, extract native text, assess bounded source quality and correspondence, then archive privately to R2 and verify full restored hashes. Preserve originals. Integration requires prior-data preservation, static/API and HTTP checks and private-layer exclusion; primary dates remain a separate source-bound review. No source PDF or raw OCR/renders belong in GitHub Pages. Existing private backup proofs remain unchanged; this metadata-only plan is saved in GitHub and needs no new R2 source snapshot or Pages deployment.

For eventual full coverage, catalog discovery and ingestion are separate work streams: resume unobserved listing ranges only through normal browser access, retain observed provenance, and increase ingestion volume only after measuring review/storage workload. This frozen 25-file plan does not address the 467 non-PDF pairs; those require format-specific processing plans. Current limitations remain explicit rather than treating sampling as complete corpus coverage.

Validation: catalog counts and source hashes, all registry evidence pins, published URL equality, phase-02 completion, 25 distinct new official/provenance-backed URLs, zero overlap with 225 published URLs, five exact first-wave parent rows and pinned parent hash. Working tree contains only audit/planning metadata, script and documentation changes; live viewer unchanged.
