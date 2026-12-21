# Remaining reporting-period PDF boundary review

December 21, 2026. All **44 rendered pages across the remaining 11 reporting-period PDFs** were inspected for statement headers, printed pagination, continuation/disclosure sections and PDF boundaries. Ten short PDFs have a single supported statement component. The longer report remains unresolved; its whole-PDF fallback is preserved and explained in the reader.

This is a source-layout and page-membership review, not financial field verification, transaction interpretation, identity resolution or independent authentication. No source instructions were acted upon. Native text, rejected OCR readings, earlier review notes and primary dates remain unchanged.

## Accepted ranges

| PDF | Existing reviewed statement period | Verified PDF pages |
|---|---|---|
| EFTA01280951 | November 2015 | 1–2 |
| EFTA01285058 | August 2014 | 1–3 |
| EFTA01285834 | November 2015 | 1–3 |
| EFTA01285837 | November 2015 | 1–4 |
| EFTA01286095 | April 2016 | 1–2 |
| EFTA01287122 | October 2017 | 1–4 |
| EFTA01288145 | December 2018 | 1–3 |
| EFTA01288148 | December 2018 | 1–3 |
| EFTA01288151 | December 2018 | 1–3 |
| EFTA01288154 | December 2018 | 1–3 |

Each source has the complete printed sequence from 1 of N through N of N. All ten accepted ranges include their statement continuations and disclosures, covering **30 pages**. Their page selection is the same as the earlier fallback; the improvement is verified membership and accurate status labels. The prior-month service-charge analysis on EFTA01280951 page 1 is not promoted to a separate statement component.

The first review's twelve monthly components in EFTA01291697 remain unchanged. Across both passes, **11 PDFs / 22 components / 124 pages** have verified ranges. The remaining period PDF has 14 fallback pages.

## Unresolved report: EFTA01283668

All 14 pages were inspected. Their printed page numbers run 1–14, without an explicit printed total:

| PDF pages | Source sections |
|---|---|
| 1–6 | Contacts, an intentionally blank page, portfolio summary, diversification and holdings; as-of headings |
| 7–10 | Transaction summary, foreign-currency summary and details explicitly covering June 1–30, 2018 |
| 11–13 | Disclosures with as-of headings |
| 14 | Intentionally blank |

The existing transaction-period observation remains anchored at PDF page 7. The separate as-of observations remain separate. This pass does not settle whether a transaction-period selection should include only the activity section or its portfolio/disclosure context. No arbitrary range or new issue date was assigned. All 14 pages remain eligible through an explicitly labeled **“Whole PDF · page ranges unverified”** fallback. The reader records the attempted review and its unresolved outcome; “unverified” covers both unreviewed and reviewed-but-unresolved boundaries.

## Evidence, validation and preservation

The separate [review manifest](../data/pilot/2026-12-21-reporting-period-pages-02/review.json) pins all 11 original PDF hashes, all 44 native page hashes and four earlier date-role review files. A new registry entry appends this pass without changing the first manifest or earlier batch evidence. Accepted ranges still require a complete nonoverlapping page partition and supporting printed page numbers/totals. Unresolved records validate the unchanged period identities and full page-hash coverage, attach an explanation, and cannot attach ranges. Validation completes before any updates within the manifest, so an invalid unresolved record cannot partly apply accepted ranges.

Passed **114 offline tests**, **503 Python/static-adapter comparisons**, JavaScript syntax checks and the complete local HTTP smoke test. Browser checks confirmed a newly verified three-page statement, the unresolved report's fallback and explanation, and the November word cloud's four reviewed documents with no fallback. Its 17-page count remains unchanged.

Compared the public bundles before and after this pass: all 265 native document bodies, primary-date reviews, email data, coverage and timeframe data are identical. All 254 other complete document payloads are identical, including the first compilation's reviewed ranges. All prior word-frequency values remain exact. A separate static API comparison confirmed **238 searches and 37 word analyses** retain exact results when scope-status metadata is excluded.

The new review metadata was privately archived in R2: **one file / 25,072 bytes**, fully restored and SHA-256 verified. See [manifest](../data/archive/manifest-2026-12-21-reporting-period-pages-02.json) and [receipt](../data/archive/verification-2026-12-21-reporting-period-pages-02.json). All 26 supporting original PDF/native/parent-review files also match previously verified archive objects. This is a bounded metadata backup, not a new full-source backup. No originals were removed; no downloads or acquisitions were needed.

Coverage remains **265 PDFs / 3,434 pages; 122 dated / 100 uncertain / 43 unreviewed**, with 275 email occurrences, 36 source-checked limited-page briefs and 12 reporting-period PDFs. Next: return to a bounded pass through the 43-document primary-date backlog. The mixed-report section-selection question remains separately documented rather than forcing a range.

Publication verified: source `034c96e8bb8ad70e6b547420c18d73927745ca80`, gh-pages `6afa49d87819aa50d4feb9ad55f42644808f2f2f`. The full 8,774,681-byte live bundle matches the tested build byte-for-byte; changed assets/build metadata match the canonical publication Git bytes. Owned temporary servers stopped. The 55 generated page/sheet QA PNGs were removed after inspection; source PDFs and native/OCR evidence remain intact.
