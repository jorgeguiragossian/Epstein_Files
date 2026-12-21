# Reporting-period page ranges

December 21, 2026. Period searches and reporting-period word clouds now select the reviewed statement component pages of `EFTA01291697`, rather than including its entire 94-page compilation for any monthly match. February 2015 selects PDF pages **81–87**; January selects **88–94**. A range crossing January 31 and February 1 includes both components once. Endpoints are inclusive, and open-ended bounds remain supported.

## Source review

All 94 source-visible header/footer pairs were inspected at PDFium scale 1.8: the top 18% and bottom 20% of each page. Printed page numbers and totals complete each component and reset at the next cover; repeated period headings were compared with the twelve previously reviewed cover intervals. This is a component-membership review, not a new full-content, transaction, balance, identity or authentication review. Disclosures and terms remain part of their statement component. Native text and rejected OCR readings are unchanged.

| Statement month (2015) | PDF pages |
|---|---|
| December | 1–9 |
| November | 10–17 |
| October | 18–25 |
| September | 26–34 |
| August | 35–42 |
| July | 43–49 |
| June | 50–58 |
| May | 59–65 |
| April | 66–72 |
| March | 73–80 |
| February | 81–87 |
| January | 88–94 |

The separate, source-bound [review](../data/pilot/2026-12-21-reporting-period-pages/review.json) pins the original PDF, all 94 native page hashes and the earlier date-role evidence. Its hash is registered in `viewer-batches.json`. The loader checks the complete, nonoverlapping page partition, source pagination and unchanged period identities before attaching any in-memory ranges. Earlier review files remain frozen. The reader distinguishes current behavior from historical review notes and provides component-boundary links.

## Selection and fallback

Search text, curated literal-name filters, dataset and primary-date filters intersect the selected pages. The reader opens the first matching page. Word counts and their source references use those same complete pages; this does not filter individual transaction rows or establish a document issue date. Multiple matching periods contribute the union of their pages, without double counting.

The other **11** reporting-period PDFs still lack reviewed component boundaries. They retain whole-PDF selection with a visible **“Whole PDF · page ranges unreviewed”** badge. Search summaries and reporting-period word analysis count reviewed-range documents and fallback documents separately. If a document has both known and unknown matching components, it uses the explicitly labeled fallback; a nonmatching unknown component does not broaden the selection. Invalid ranges fail validation rather than silently becoming fallback.

For November 30, 2015, the word cloud now includes **17 pages from four documents**, versus 103 previously: eight reviewed pages from this compilation and nine fallback pages from three other PDFs. For February 2015 it includes seven pages from this compilation alone. Primary-date word analysis and timeframe briefs retain their previous selection rules.

## Validation and preservation

Passed **111 offline tests**, **459 Python/static-adapter comparisons**, JavaScript syntax checks and the complete local HTTP smoke test. Tests cover inclusive/open bounds, disjoint and overlapping ranges, name/text/date intersections, malformed scopes, explicit fallback and atomic rejection of changed evidence. Browser checks confirmed the February result badge, page 81 opening, matching-page links and seven-page word cloud. Historical-note labeling was clarified after that check.

Compared the complete new public bundle with the previous bundle: all 265 document bodies, primary-date reviews, email catalog, coverage and timeframe data are identical. All 264 other complete document payloads and all prior word-frequency values are identical. Only the target document's added page-scope metadata and its indexed period ranges differ.

Private R2 backup of the **one new review file / 28,742 bytes** was fully restored and SHA-256 verified; the original PDF/native/earlier date-role evidence remain in their existing wave-23 archive. See [manifest](../data/archive/manifest-2026-12-21-reporting-period-pages.json) and [verification receipt](../data/archive/verification-2026-12-21-reporting-period-pages.json). This is a bounded metadata backup, not a fresh backup of all sources. No originals were removed.

Coverage remains **265 PDFs / 3,434 pages; 122 dated / 100 uncertain / 43 unreviewed**, with 12 reporting-period PDFs. Next: inspect the remaining 11 period PDFs in a bounded pass and add page ranges only where their source pagination supports them. Primary-date backlog and new catalog acquisition remain separate work.

Publication verified: source `62c1a3d3f5def3e3740112410a6bf2a6af8611bd`, gh-pages `98c8a65c8f6a3591c0a3918e1fbe4264885846ca`. GitHub Pages reports built; the complete 8,762,676-byte live data bundle matches the tested build byte-for-byte. Changed live HTML/JavaScript and build metadata match the committed publication bytes (Git normalizes Windows text line endings). Current/historical note labels and whole-PDF fallback badge were separately verified in the local browser. Owned temporary servers stopped.

Follow-up: the [remaining-PDF review](reporting-period-page-scopes-02.md) adds ten verified single-statement ranges and records one unresolved report. Its current coverage supersedes the earlier fallback counts above; the first source review remains unchanged.
