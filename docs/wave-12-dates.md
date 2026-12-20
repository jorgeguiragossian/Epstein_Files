# Wave 12 primary dates — December 20, 2026

Five source-bound primary-date reviews are complete: three dated, two uncertain. Each review cites source PDF page 1, pins its native UTF-8 text hash and preserves its exact evidence quote. This is same-assistant editorial adjudication, not independent authentication, full-content review or a corrected transcript.

| Document | Primary date | Role and rationale |
|---|---|---|
| EFTA00009747 | 2019-11-19 | Court filing: printed docket header `Filed 11/19/19`. Distinct from alleged August events and page-20 handwriting. |
| EFTA00019484 | 2021-03-24 | Outer email sent date. Earlier quoted emails and proposed March 29 grand jury schedule remain separate. |
| EFTA00027884 | 2019-12-11 | Transcript conference/session date on cover; does not establish production or filing day. |
| EFTA00033965 | Uncertain | Note records an observation interval; an endpoint does not establish note creation/issue day. |
| EFTA00039022 | Uncertain | Calendar start/end, created, modified and DTSTAMP are distinct metadata roles; no single issue/export day established. No attendance or participant inference. |

The explicit `court_filing` role is now supported by the date validator and labeled “Court filing date” in the reader/timeframe card. Existing date roles and all native text remain intact. Use displayed calendar days with no timezone inference/conversion. The observation note and calendar export remain excluded from primary-date ranges. OCR findings still predate this separate review; the failed handwriting/printed-date OCR is not the basis for the filing date.

Totals: **210 PDFs / 2,953 pages; 79 dated / 71 uncertain / 60 unreviewed**. Three documents become eligible for dated timeframe/word-cloud indexing. Prepared/source-checked briefs remain 36; date-evidence-only documents increase to 43. Reporting-period PDFs remain six. Email catalog is unchanged at 212 occurrences / 138 scoped reviews / 69 lossless body breakdowns; unique messages and contact counts remain unverified.

Validation: 102 offline tests, 176 Python/static API comparisons, targeted date inclusion/exclusion and complete HTTP smoke. Browser QA checked the reader label, date-evidence navigation and expanded timeframe citation card. All 210 document bodies and the complete email catalog are byte-equivalent as parsed payloads; all prior 205 complete document payloads and analysis entries are preserved. Only these five date reviews and corresponding three newly eligible analysis entries changed. No new briefs, OCR replacements or raw private layers published.

Private R2 snapshot: `data/archive/manifest-2026-12-20-wave-12-dates.json`, **28 files / 3,894,722 bytes**. Every unique object restored temporarily and SHA-256 checked; remote manifest matched byte-for-byte and local inventory revalidated. Pinned verification receipt alongside manifest. Originals retained; credentials remain encrypted outside Git.

Next: prepare the next five frozen phase-02 selections from dataset 10, acquire through normal browser access, and repeat bounded source-quality review/private backup before integration. Fifteen planned documents remain unacquired. Catalog listing coverage remains historical and incomplete; no new full-release completeness claim.
