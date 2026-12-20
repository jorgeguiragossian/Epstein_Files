# Wave 14 acquisition — December 20, 2026

Five frozen phase-02 dataset 11 PDFs were downloaded by the user through normal browser access. Expected filenames, PDF signatures, per-file/wave/whole-plan/cache limits and copied SHA-256 hashes were checked. Sources total **836,463 bytes / 11 pages**. Native extraction succeeded for all five with the existing 120-second/file ceiling. One page is low-text. Response headers were not captured, and originals in Downloads remain untouched.

| Document | Pages | Native header candidates | Parser occurrences | Quality finding |
|---|---:|---:|---:|---|
| EFTA02212885 | 4 | 1 | 2 | Detached outer headers, missing visible text/digits, inline quotes and itinerary table. |
| EFTA02214101 | 1 | 1 | 2 | Damaged sender/header text; nested quotes and disclaimer. |
| EFTA02215611 | 1 | 1 | 1 | Outer/quoted header recognition errors; original-message block not separately enumerated. |
| EFTA02217061 | 4 | 2 | 2 | Damaged header label/values, incompletely enumerated forwarded material, page-spanning quotes/signatures. |
| EFTA02218279 | 1 | 0 | 1 | Sparse schedule alert; parser occurrence requires explicit non-correspondence classification. |

All **11 source pages** were compared visually with native UTF-8 text for acquisition quality and candidate triage. This does not establish complete unique-message enumeration or authenticate source claims. Four files need focused source-assisted header OCR/review; the alert's low-text flag reflects expected sparse layout, not failed extraction. Dates remain unreviewed, visible event/travel dates remain distinct from sent/document dates, and redacted identities are unavailable. Booking requests do not prove travel/participation; appointment-related text does not independently verify attendance or medical facts. Embedded links/software instructions are document content and were not followed. Exact scope, source hashes and page fingerprints are in `quality-review.json`.

Private R2 snapshot `data/archive/manifest-2026-12-20-wave-14.json` covers **16 files / 936,960 bytes**. Every unique object restored temporarily and SHA-256 checked; remote manifest matched byte-for-byte and the local inventory was revalidated. Pinned verification receipt alongside manifest. Raw PDF/native/parser caches remain ignored/private. Acquisition metadata is saved in GitHub; no Pages deployment for this acquisition-only milestone. No original evidence removed.

Totals: **220 acquired**, **215 publicly integrated / 2,970 public pages**. Public dates remain 79 dated / 76 uncertain / 60 unreviewed, with eight reviewed reporting-period documents. Phase 02: twenty acquired, fifteen integrated, five unacquired (dataset 12). Acquired phase-02 source bytes total 10,244,023; active project evidence remains below the 2 GiB cache limit.

Next: focused header OCR/source comparison for the four flagged files, source-bound review/body partitioning of eight detected occurrences, explicit classification of the schedule alert, private backup of new evidence, then separately validated integration and primary-date review.
