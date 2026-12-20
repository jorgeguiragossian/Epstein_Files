# Coverage after the third expansion — December 20, 2026

The viewer contains **250 PDFs / 3,272 pages**. All 25 phase-03 selections are acquired, integrated and primary-date reviewed: 18 dated and seven uncertain. The full viewer has **106 dated / 84 uncertain / 60 unreviewed documents**, 36 source-checked briefs, 70 date-evidence-only documents and ten reviewed statement periods. Date review does not establish full content review or authenticity.

The historical catalog contains **23,980 observed PDF dataset/URL pairs**, of which 250 are integrated and **23,730 remain outside the viewer**. It also contains 467 non-PDF pairs: 436 MP4, 12 M4A, ten XLSX, four CSV, two XLS, one AVI, one MOV and one MP3. These are observed URL pairs, not unique content or a current full-release total. Catalog observations end November 7, 2026. This audit makes no fresh availability, DOJ completeness, remote R2 listing or billing claim.

| Dataset | Observed PDF pairs | Published PDFs | Published pages | Remaining observed PDF pairs | Unreviewed dates |
|---|---:|---:|---:|---:|---:|
| 1 | 3,147 | 17 | 17 | 3,130 | 7 |
| 2 | 565 | 17 | 18 | 548 | 7 |
| 3 | 76 | 17 | 509 | 59 | 7 |
| 4 | 151 | 17 | 337 | 134 | 4 |
| 5 | 118 | 17 | 17 | 101 | 7 |
| 6 | 13 | 13 | 487 | 0 | 6 |
| 7 | 17 | 17 | 660 | 0 | 9 |
| 8 | 10,595 | 27 | 179 | 10,568 | 2 |
| 9 | 3,023 | 27 | 282 | 2,996 | 2 |
| 10 | 3,050 | 27 | 137 | 3,023 | 5 |
| 11 | 3,050 | 27 | 49 | 3,023 | 0 |
| 12 | 175 | 27 | 580 | 148 | 4 |

Datasets 6 and 7 cover all PDF URLs in this stored snapshot, not a verified complete current release. Datasets 9–11 have listing observations only through page 60, with page 61 next unobserved. Other datasets' then-advertised pages were observed historically. Dataset 8 accounts for 10,568 remaining observed PDF pairs, but choosing files from this pool alone would not fix missing catalog discovery elsewhere.

## Review and storage workload

Phase 03 added **13,088,755 source bytes / 280 pages**. Acquisition-quality comparison inspected 70 pages; this is sampled scope, particularly eight of 194 directory/index pages. There were 28 local OCR attempts and 30 new source-bound correspondence reviews/partitions. The complete viewer now has 262 detected email occurrences, 188 scoped reviews and 118 partitions; 74 occurrences lack scoped reviews and 144 lack body partitions. These differences are coverage counts, not proof of unique messages, correspondence eligibility or contacts. No contact ranking is ready.

The sixty-document primary-date backlog is saved in `data/pilot/2026-12-20-phase-03-completion/date-review-backlog.json`. It references already published PDFs, so a separate bounded review pass can improve date coverage without new downloads. A reviewed result may remain uncertain; do not force a primary date. The eighty-four uncertain records likewise must not be relabeled dated without adequate evidence. Most date-eligible documents have date evidence rather than source-checked briefs; summarization coverage is another distinct backlog.

Local `data/pilot` files occupied **621,938,768 bytes (about 593 MiB)** before writing this audit, leaving about **1.42 GiB** under the 2 GiB active-pilot limit. This excludes Downloads, temporary QA sheets and software dependencies. Five final phase-03 archive inventories contain 201 unique content objects / **34,973,030 bytes**. All local objects still match their pinned manifests and completed restore-verification receipts. This is the latest five snapshots only, not the whole remote bucket, historical versions or billable usage. No files were removed or moved; local copies and Downloads still consume laptop space.

The latest wave alone added 202 pages while the first added nine. File-count batches do not predict page or review cost. Retain five-file acquisition waves, per-file/wave/phase byte limits, the 2 GiB cache limit, 1 GiB free-disk reserve and extraction timeouts. Keep original files until an explicitly scoped cleanup has verified backup and restoration; this audit performs no cleanup. No paid OCR, live AI or monetary cost estimate is enabled.

## Recommended next milestone

Resume **read-only catalog discovery at dataset 9, listing page 61**, through normal browser access, with a bounded ten-page observation pass. Record each successful page and stop on access barriers, missing pages or changed pagination. Then do equivalent bounded passes for datasets 10 and 11. No file URLs should be inferred or silently substituted. Keep these observations separate from the frozen November catalog and sample plans until reviewed.

After the catalog pass, choose the next acquisition plan from provenance-backed URLs, excluding all 250 published selections and preserving budget limits. In parallel work streams, future bounded passes can address existing date/correspondence/brief backlogs; no new delegated work is launched here. The 467 other-format pairs require a separate format-specific plan before ingestion. Eventual full coverage requires catalog discovery, ingestion and review to scale together.

## Evidence and validation

The new frozen checkpoint is `data/pilot/2026-12-20-phase-03-completion/coverage-audit.json`; the original 225-document baseline and phase-03 plan remain immutable. `scripts/audit-phase-three-completion.py` checks all registry evidence pins, exact published/selected URL equality, catalog/provenance hashes, all 25 sample completions, all five final archive receipts and current local inventories, per-dataset totals and the sixty-document backlog. No source text or raw OCR is added to Git. This metadata-only checkpoint is saved to GitHub; live viewer data is unchanged and no Pages rebuild or new R2 source snapshot is needed.
