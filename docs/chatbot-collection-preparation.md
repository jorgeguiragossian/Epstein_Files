# Collection-wide chat: offline preparation

The user’s target remains one assistant that can search all indexed documents, with selected-document and filtered scopes available. The deployed Worker remains a private single-document prototype. No collection index, provider file upload or new model call has been made by the assistant.

## Coverage inventory

`collection-text-coverage.json` inventories the already published265PDF/3,434page pilot, pinned to its public bundle hash. After removing EFTA-number footer tokens, a simple count of alphabetic tokens found2,500pages with at least60tokens,317with20–59,and617with fewer than20.204PDFs have at least one page with20tokens;61have none at this threshold. These are text-volume screening heuristics, not validation that OCR is accurate or that every page is searchable. All265documents remain in the catalog, including metadata for image/sparse files. Native text is unchanged.

## Next implementation milestone

Prepare a reproducible page-aware export and a small mixed-document retrieval test cohort before a full index upload. Keep stable document/page/source hashes, native versus editorial provenance, text-quality limitations and date uncertainty. Coverage must distinguish catalog membership from searchable contents. The134uncertain-date PDFs must not be excluded from chat merely because they are ineligible for primary-date filtering.

Use retrieval to find relevant excerpts before answering collection-wide questions. The answer service must resolve evidence to trusted page records and links, preserving claim-specific support checks. Single-document direct context remains useful as a baseline. Do not silently present incomplete retrieval as an exhaustive count or claim no other documents exist. Exhaustive questions require a separate coverage-aware workflow.

Hosted OpenAI file search was the recommended starting option in the original plan; exact file/page packaging, cost, indexing permissions and retention need review before paid indexing or uploads. Keep R2 original evidence private. Only explicitly selected published text belongs in the prototype search corpus.

Continue broader answer/adversarial testing and add persistent access/rate/usage controls before public release. Source quotation presence is not semantic entailment. Do not infer wrongdoing, hidden identities or source truth from mentions or relationships.

## Completed offline export and smoke cohort

Reproduce with:

```text
python scripts/build-chatbot-collection.py
python -m unittest chatbot.tests.test_collection
python scripts/check-chatbot-retrieval.py
```

The bundle must match the pinned public snapshot. `chatbot/collection.py` exports untouched native UTF-8 text and separates editorial annotations into the document catalog. Every page has PDF/source and native-text hashes, a stable content-addressed page ID and trusted source/viewer links. The full catalog retains265PDFs/3,434pages, including61documents with no page above the provisional20-word threshold. Exported native text covers2,817pages;617remain in coverage metadata with their sparse status. The page-text JSONL is6,115,813bytes. All generated payloads stay under ignored `tmp/chatbot-collection/`; the checked-in summary pins their exact bytes/hashes. No originals or private OCR were copied.

Five-document cohort:

| Document | Role | Exported pages / PDF pages |
|---|---|---|
| EFTA00064578 | Camera documentation email chain |5 /6|
| EFTA00009658 | Protective-order packet |5 /6|
| EFTA01280951 | Bank statement with uncertain primary date and reviewed period |2 /2|
| EFTA01263093 | Warrant packet with historical/issue-date distinctions |9 /9|
| EFTA00000017 | Image-only/sparse metadata control |0 /1|

Cohort:24catalogedPDFpages/21exportednativepages. The short final camera-email page is screened out by this text-volume policy; the one-document baseline still supplies all6pages. That difference must remain visible when comparing modes. A threshold is a provisional coverage choice, not a claim every excluded page lacks useful content.

Six functional tests passed: full-source mapping/text hash preservation, image metadata/uncertain-date retention, deterministic export/roundtrip text, source pin/destination guards, corrupt page mapping rejection and scoped SQL/date filters. The bank statement's reporting period remains separate from a primary day; primary-date queries do not silently promote period endpoints. Reporting-period metadata is preserved but the offline baseline does not yet implement period-overlap search.

`chatbot/retrieval-cases.json` declares20smoke cases before scoring. The in-memory SQLite FTS5/BM25 baseline found expected evidence for all19graded retrieval/filter/metadata cases at their declared top5/top10 limits; raw rankings are in `retrieval-baseline-results.json`. These keyword-friendly cases in a tiny cohort are not a representative semantic-search benchmark. No query/expected-page tuning was performed after seeing scores. The remaining missing-camera-details case is deliberately ungraded at retrieval stage: related hits do not establish the requested facts, and a later answerer must still abstain. No new live AI answer-quality tests were performed.

Next: prepare a page-file/metadata mapping for a small hosted retrieval trial and review its upload scope, permissions, retention and costs before creating a provider index. Keep page citations resolved through trusted records. The existing private Worker remains version4 with one-document direct context; its code, secrets, public viewer and school deliverables are unchanged. No redeployment or secret entry is needed for this offline milestone.
