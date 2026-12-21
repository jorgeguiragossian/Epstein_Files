# Existing-document date review 06

December 21, 2026. Five existing PDFs were selected from the 38-document primary-date backlog. **Nineteen selected full source pages** were visually compared with native text at PDFium scale 1.8. The PDFs contain **117 pages** in total; all native page hashes are provenance bindings, while the other 98 pages remain outside this pass's visual scope.

| Document | Primary-date result | Inspected PDF pages and date roles |
|---|---|---|
| EFTA00006055 | **Uncertain** | 1, 2, 10, 11. Mixed brochure/application packet. A handwritten 10/15/19 in the application signature/date field is a component entry, not an issue or assembly day for the whole PDF. Printed revision markers and deadlines are separate. |
| EFTA00009550 | **2007-05-08**, transcript session | 1, 2, 34–36. Cover, introductory testimony page and reporter certificate agree on the session day. The certificate is separately dated May 23, 2007. |
| EFTA00009676 | **Uncertain** | 1, 2, 36, 37. Cover gives **April 2008** without a day. No April 1 placeholder assigned; an older attachment form/version marker and unfilled date fields do not supply one. |
| EFTA00039295 | **2008-01-24**, report | 1, 2, 17. Uses the Program Statement's explicit DATE field, repeated in inspected headers. **Corrected copy 2/11/2008** remains a separate correction/version day. |
| EFTA02731023 | **2023-07-24**, letter | 1, 13, 16. Explicit letter date. The September 1, 2023 response deadline and earlier events/correspondence are separate. |

The primary date for the policy statement describes its printed statement date, not the later correction day or its current legal status. The testimony session is distinct from preparation/certification of the transcript. The brochure's handwritten component date is omitted from native text; no replacement or identity/signature inference was made. The guide's known month is retained in the note, with no invented day. The uncertain outcomes apply to this scoped inspection, not a claim that every page is dateless. No source instructions, requests, links or contact details were acted upon.

## Preservation and validation

Five source-bound annotations were appended to the consolidated original-pilot date reviews. All **62 earlier review rows remain exact**, checked against the prior archived snapshot. The [pass annotations](../data/pilot/2026-12-21-backlog-dates-06/date-reviews.json) record the days, uncertainties and limits; the [source bindings](../data/pilot/2026-12-21-backlog-dates-06/review-sources.json) pin the PDFs, native extractions, all 117 native page hashes, prior backlog and consolidated metadata hashes.

All 265 document bodies, full email data and name vocabulary/counts remain unchanged. All **260 other complete document payloads and analysis entries remain exact**. Three newly dated documents add **69 pages** to primary-date word analysis and timeframe selection. No new briefs, reporting periods or statement-page ranges were added; the eleven verified period PDFs and one unresolved fallback remain unchanged.

Passed **114 offline tests**, **554 Python/static-adapter comparisons**, the complete HTTP smoke test and source/native/preservation checks. Tests cover the supported session/statement/letter days and exclude the component signature day, invented month-start day, reporter certification, correction marker and response deadline as primary dates. No UI/layout changes or fresh visual-browser QA claimed. The temporary test server was stopped.

## Archive and checkpoint

Private R2 backup: **three metadata files / 106,518 bytes**, including new annotations, source mappings and a private consolidated-date snapshot. All three objects were restored and SHA-256 verified, with the remote manifest and local inventory rechecked. See [manifest](../data/archive/manifest-2026-12-21-backlog-dates-06.json) and [receipt](../data/archive/verification-2026-12-21-backlog-dates-06.json). The ten supporting original PDF/native files match earlier verified archive objects. No new downloads, duplicate original copies, OCR or native repair were needed; original files remain intact.

Totals: **265 PDFs / 3,434 pages; 128 dated / 104 uncertain / 33 unreviewed**. Still 275 email occurrences, 201 scoped correspondence reviews, 130 body partitions and 36 source-checked limited-page briefs. There are **92 date-evidence-only** eligible documents. The [new 33-document backlog](../data/pilot/2026-12-21-backlog-dates-06-completion/date-review-backlog.json) equals the previous 38 with only these five reviewed outcomes removed; earlier checkpoints remain frozen.

Next: another bounded date-review pass from the remaining 33. Keep month-only and component dates separate from supported day-level primary dates, with explicit page limits for longer transcripts and image-heavy packets.

Publication verified: source `4d13075a376bc398bc3200a9d6719b769fc6626b`, gh-pages `3c9beb16a4525cb52c3966c1688bec15f5c8beee`. The full 8,900,647-byte live bundle matches the tested build byte-for-byte, with 128 dated / 104 uncertain / 33 unreviewed. Live metadata/assets match canonical publication Git bytes, allowing only Git Windows newline normalization. The frozen 33-document checkpoint pins the same bundle. Temporary test server stopped; 24 generated QA PNGs removed after inspection, with original PDF/native/OCR evidence intact.
