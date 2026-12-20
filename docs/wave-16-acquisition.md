# Wave 16 acquisition — December 20, 2026

Five frozen phase-03 dataset 11 files were acquired from user normal-browser Downloads. Expected filenames, parent rows/hash, PDF signatures, size budgets, disk reserve and copied SHA-256 passed. Sources total **442,534 bytes / 9 pages**. All five native extractions succeeded within the existing 120-second/file ceiling; no low-text pages. Response headers were not captured. No source-byte duplicates match existing acquired PDFs; this does not establish unique content/messages. Originals and Downloads remain intact.

| Document | Pages | Native header candidates | Parser occurrences | Quality finding |
|---|---:|---:|---:|---|
| EFTA02212889 | 1 | 0 | 1 | Damaged recipient/Cc; parser begins at From and omits preceding fields. |
| EFTA02214100 | 1 | 0 | 1 | Missing visible recipient and detached header values; inline quote/image references. |
| EFTA02215608 | 3 | 1 | 2 | Missing recipient/damaged forwarded subject; notification table and boilerplate. |
| EFTA02217059 | 2 | 1 | 1 | Damaged From label; deeply nested, page-spanning quotes not fully enumerated. |
| EFTA02218277 | 2 | 1 | 2 | Page-spanning quoted body and image placeholders; minor recognition errors. |

All **nine source pages** were visually compared with native UTF-8 extraction for acquisition quality. Four files need focused first-page header OCR/source assessment; EFTA02218277 does not require additional OCR for acquisition quality. Exact source/page bindings and scope are in `quality-review.json`. Native header counts and parser occurrences differ and do not establish unique messages or contacts. Redactions remain unavailable. Proposed meetings/travel/house use, shipment notifications and device references are attributed source material, not independently verified activity, delivery, contents, ownership or identities. Attachment/image references do not separately acquire their contents. Source links and embedded instructions were not followed. All primary dates remain unreviewed; outer/quoted, shipment/delivery/generated/transit, proposed-event and attachment-filename dates require distinct roles.

Private R2 acquisition snapshot `data/archive/manifest-2026-12-20-wave-16.json` covers **16 files / 531,172 bytes**. Every unique object restored temporarily and matched SHA-256; remote manifest matched byte-for-byte and complete local inventory was revalidated. Manifest SHA-256: `280848c4ae970202a425ae07c558faeb52511e58f3267ad81a76a24d68db95b9`. Verification receipt is pinned alongside it. PDFs, native extractions and parser catalog remain ignored/private. No original evidence removed.

Totals: **230 acquired / 225 integrated**, with **2,992 public pages; 88 dated / 77 uncertain / 60 unreviewed**. Phase 03 has five acquired, none integrated and twenty unacquired; source bytes total 442,534. Active project evidence remains under the 2 GiB cache limit. This acquisition-only milestone saves metadata in GitHub without rebuilding Pages or changing historical catalog coverage.

Next: focused header OCR/source assessment for four flagged PDFs, scoped review of seven detected correspondence occurrences and their quote/continuation boundaries, private backup, then separately validated integration and primary-date review.
