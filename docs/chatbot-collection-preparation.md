# Collection-wide chat: offline preparation

The user’s target remains one assistant that can search all indexed documents, with selected-document and filtered scopes available. The deployed Worker remains a private single-document prototype. No collection index, provider file upload or new model call has been made by the assistant.

## Coverage inventory

`collection-text-coverage.json` inventories the already published265PDF/3,434page pilot, pinned to its public bundle hash. After removing EFTA-number footer tokens, a simple count of alphabetic tokens found2,500pages with at least60tokens,317with20–59,and617with fewer than20.204PDFs have at least one page with20tokens;61have none at this threshold. These are text-volume screening heuristics, not validation that OCR is accurate or that every page is searchable. All265documents remain in the catalog, including metadata for image/sparse files. Native text is unchanged.

## Next implementation milestone

Prepare a reproducible page-aware export and a small mixed-document retrieval test cohort before a full index upload. Keep stable document/page/source hashes, native versus editorial provenance, text-quality limitations and date uncertainty. Coverage must distinguish catalog membership from searchable contents. The134uncertain-date PDFs must not be excluded from chat merely because they are ineligible for primary-date filtering.

Use retrieval to find relevant excerpts before answering collection-wide questions. The answer service must resolve evidence to trusted page records and links, preserving claim-specific support checks. Single-document direct context remains useful as a baseline. Do not silently present incomplete retrieval as an exhaustive count or claim no other documents exist. Exhaustive questions require a separate coverage-aware workflow.

Hosted OpenAI file search was the recommended starting option in the original plan; exact file/page packaging, cost, indexing permissions and retention need review before paid indexing or uploads. Keep R2 original evidence private. Only explicitly selected published text belongs in the prototype search corpus.

Continue broader answer/adversarial testing and add persistent access/rate/usage controls before public release. Source quotation presence is not semantic entailment. Do not infer wrongdoing, hidden identities or source truth from mentions or relationships.
