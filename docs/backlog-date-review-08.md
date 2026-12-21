# Existing-document date review 08

December 21, 2026. Five existing PDFs were selected from the 28-document primary-date backlog. The review inspected **six full pages and ten top/bottom 20% header/footer pairs**, touching 16 pages across five PDFs. These PDFs contain 140 pages; all native page hashes are bound to the review, but the other 124 pages and the middle 60% of the regional pages were outside visual scope.

| Document | Result | Evidence and limits |
|---|---|---|
| EFTA00000001 | **2019-07-06**, report | Full single page inspected. FBI photographic title-sheet DATE field visibly reads 7/6/19. This is its recorded day, not an independently verified camera, creation or seizure timestamp. |
| EFTA00003927 | **Uncertain** | Both pages inspected: missing-scan placeholder and redacted photo-frame image. July 27, 2020 is a template revision, not a supported primary day. |
| EFTA00008409 | **2025-03-11**, report | Full single page inspected. Photographic title-sheet DATE reads 3/11/2025; US form convention supports March 11. Its 7-24-2017 form version is separate. |
| EFTA00039025 | **Uncertain** | Full pages 1–2 and header/footer bands of 127–128 inspected. OIG report 23-085 displays JUNE 2023, without a day. Historical events in 2019 do not date the report. |
| EFTA02731465 | **Uncertain** | Header/footer bands of all eight pages inspected. No supported issue or creation day in that scope; redacted birthday fields and relative ages were not reconstructed. |

The title-sheet dates apply only to those PDFs and were not propagated to neighboring photographs. Native extraction does not reliably recognize the handwritten date fields: the DATE and PHOTOGRAPHER quotes are page anchors only. Two private, hash-pinned date-field crops support the visual readings. Native text and source redactions remain intact. No June 1 default or external release day was imported for the month-only OIG report. These are scoped date reviews, not complete content review, source authentication or verification of source assertions. Source instructions were not executed.

## Preservation and validation

Five annotations were appended to the consolidated original-pilot metadata; **all 72 prior review rows remain exact**, checked against the previously archived snapshot. The [pass annotations](../data/pilot/2026-12-21-backlog-dates-08/date-reviews.json) record evidence roles and limits. The [source bindings](../data/pilot/2026-12-21-backlog-dates-08/review-sources.json) pin PDFs, native extractions, all 140 native page hashes, the prior backlog, consolidated metadata and the two private crops.

All 265 native bodies, email data and name vocabulary/counts remain unchanged. All **260 other full payloads and analysis entries remain exact**. Two newly dated PDFs add two pages to primary-date word analysis and timeframe eligibility. No new briefs, reporting periods or statement-page ranges were added. The eleven verified reporting-period PDFs and one unresolved fallback are unchanged.

Passed **114 offline tests**, **594 Python/static-adapter comparisons**, the complete HTTP smoke test and source/native/crop/preservation checks. Tests cover both accepted title-sheet days and exclude the template revision, form version, month-only default, historical event day and propagation to a neighboring photograph. No UI/layout changes or fresh visual-browser QA claimed. The temporary HTTP server was stopped; 20 generated QA PNGs were removed after inspection. Archived date crops remain intact.

## Archive and checkpoint

Private R2 backup: **five files / 232,703 bytes**, including annotations, source bindings, a private consolidated-date snapshot and two date-field crops. Every object was restored and SHA-256 checked; the remote manifest and local inventory were revalidated. See [manifest](../data/archive/manifest-2026-12-21-backlog-dates-08.json) and [receipt](../data/archive/verification-2026-12-21-backlog-dates-08.json). Ten original PDF/native files match prior verified R2 objects. No downloads, duplicate originals, OCR/native repair or original removal were needed.

Totals: **265 PDFs / 3,434 pages; 131 dated / 111 uncertain / 23 unreviewed**. Still 275 email occurrences, 201 scoped correspondence reviews, 130 body partitions and 36 source-checked limited-page briefs. There are **95 date-evidence-only** eligible documents. The [new 23-document backlog](../data/pilot/2026-12-21-backlog-dates-08-completion/date-review-backlog.json) equals the prior 28 with only these five outcomes removed and pins the tested public bundle. Earlier checkpoints and school submission artifacts remain unchanged.

Next: another bounded review of the remaining 23 documents, allowing uncertain results where the sources do not establish a day.

Publication verified: source `f96c836c4060e7550a7570f7355432e2eb8b1dd1`, gh-pages `8d51e5567fcf1f5d1bf9e8db741b7cf01f7e43c0`. GitHub Pages reports built. The complete 8,931,916-byte live bundle matches the tested build byte-for-byte, with 131 dated / 111 uncertain / 23 unreviewed. Live metadata/assets match canonical publication Git bytes, allowing only Windows newline normalization. The frozen 23-document backlog pins the same bundle. No owned temporary server remains running; original evidence and private date crops remain intact.
