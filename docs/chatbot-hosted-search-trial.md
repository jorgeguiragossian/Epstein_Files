# Five-document hosted-search trial

## Version 7 validation diagnostics

Version 6's unsupported bank-to-camera relationship question was blocked with `ANSWER_SHAPE`, recorded as hosted-answer-004, not an abstention pass. Raw model output is unavailable, so the cause is unknown. Version 7 preserves validation requirements while separating top-level shape, unsupported-with-claims, claim count, claim fields, claim length and evidence-count diagnostic codes. The prompt now spells out the exact empty-claims insufficient-evidence response and addresses unsupported relationships explicitly. All 38 offline mock tests pass. Generated artifact syntax passes; live retry and deployment remain pending. No automatic repair, retries or raw-response logging were added. Repeat the same question after deployment; this is not yet a confirmed fix.

## Version 6 answer-mode handoff

Version 6 is prepared locally; version 5 was last verified live. Four user-reported positive searches are recorded in `chatbot/hosted-trial-results.json`, with every pasted excerpt and link checked against pinned text. These are focused retrieval observations, not aggregate accuracy results.

The `/trial` page now offers **Search passages** and **Answer with citations (model charges)**. The new protected `/api/trial/answer` route performs the same store-status check and ten-result retrieval, verifies returned chunks against pinned native pages, then makes one Responses request. Empty verified retrieval abstains before generation. There is no conversation memory, new upload, automatic retry or expansion beyond the 21 text pages. Existing single-document chat remains available.

Answer generation uses the existing model and key, `store:false`, no tools, a 1,600-token output limit and a 30-second timeout per provider request. Retrieved text is split into server-owned excerpts of at most 700 characters; contexts above 50,000 characters or 100 excerpts fail rather than silently truncate. The model returns claim text and evidence IDs; the server supplies quotes and trusted links. IDs and text matches validate provenance, not whether the claim logically follows. Source instructions are treated as data; conflicting years, date roles, missing evidence and incomplete retrieval are explicitly addressed in the prompt. These protections need live/adversarial evaluation and are not a public-launch quota system.

All 36 offline JavaScript checks passed with mocks, including seven new answer-route checks. No live generated trial answers or fresh browser layout review have been performed. Deploy the regenerated Worker artifact with the existing three bindings preserved, then open `/trial`, check mappings and choose Answer mode. First live question: “When was the search warrant issued, and how does that differ from the dates when the devices were seized?” Check that it flags the July 6 year discrepancy instead of silently correcting it. Follow with unsupported camera serial-number/price and cross-document comparison questions before expansion.

The remaining sections retain the version 5 retrieval-only setup history; version 6 adds the explicit opt-in answer mode described above.

Status: prepared offline, not uploaded or deployed. The live Worker remains version4. The user authorized proceeding with the small hosted-search trial, not a full265-document upload or public release.

## Concrete upload scope

`tmp/chatbot-search-trial/epstein-chat-search-trial.zip` contains21plain UTF-8 `.txt` files totaling37,304bytes before compression. Each file is one PDF page's untouched native text from the already public viewer. Filenames identify document, PDF page and text-hash prefix. Upload the extracted21text files, not the ZIP, JSON manifests, original PDFs, private OCR or credentials. All file hashes are pinned in `chatbot/hosted-trial-upload-manifest.json`.

Sources: EFTA00064578 email5pages, EFTA00009658 protective order5pages, EFTA01280951 bank statement2pages, EFTA01263093 warrant9pages. EFTA00000017 is retained as an image-only metadata control, with no uploaded text. Total catalog coverage remains5PDFs/24pages;3sparse pages are omitted from retrieval. This is not full265PDFsearch or a claim every uploaded page is accurately extracted.

## User setup

User supplied store ID: `vs_6b2b210294648191a175217e8497d4a8`. This is a resource identifier, not a secret. Upload completion, file mapping, expiration policy and API-key access remain unverified. Next: set this value as the Worker's plain `CHAT_VECTOR_STORE_ID` variable, deploy the prepared version 5 artifact, then run the protected mapping check.

1. Extract the ZIP locally. The folder should contain21`.txt` files; do not edit them.
2. In OpenAI Platform, select the same **Epstein Files Viewer** project as the Worker's API key. Open **Storage → Vector stores** and create a dedicated store named **Epstein Chat Search Trial**.
3. Upload only these21text files and wait until all21are indexed/completed. Do not reuse an unrelated store or upload duplicates.
4. If the dashboard exposes an expiration policy, set7days after last activity. Otherwise record that no expiry was set and arrange cleanup; do not assume automatic deletion.
5. Provide only the store ID beginning `vs_`, not a key. This resource ID is not an API credential.
6. Add Worker setting `CHAT_VECTOR_STORE_ID` with that ID. It can be a plain configuration variable; preserve existing `OPENAI_API_KEY` and `CHAT_TEST_TOKEN` secrets.
7. Deploy the regenerated self-contained `tmp/chatbot-prototype/worker-dashboard.mjs` artifact. It contains the unchanged version4 single-document answer path and a separate version5 retrieval trial at `/trial`.

Dashboard labels may vary; inspect the live page or ask for visible labels if creation/upload controls differ. There is no automatic provider upload or index creation route in this code.

## Cost and retention review

Official pricing reviewed for this step: vector-store storage up to1GB across stores is free; above the allowance, storage is$0.10/GB/day. Actual billed size includes parsed chunks/embeddings, not just the37KB input text, and existing account storage is unknown. Check the store's measured usage and billing dashboard rather than promising a zero-cost trial.

The Responses File Search tool is listed at$2.50/1,000calls plus applicable model tokens, but this first trial uses the direct vector-store search API and does not invoke the Responses File Search tool or a text-generation model. Do not multiply those tool rates into a fabricated direct-search estimate. Cloudflare/account limits also apply. The user's existing project hard budget remains an additional control, with accounting/enforcement delays possible.

Uploaded Files are persistent application state by default unless expiry is set or they are deleted. Store expiry/deletion must not be presented as guaranteed deletion of underlying Files. After this temporary trial, delete the dedicated vector store **and its21uploaded Files**, or verify separately configured file expiry. No originals are deleted from R2 or local evidence storage. API data is not used for training by default unless the account opts in; that is distinct from retention and abuse-monitoring logs. This trial does not claim Zero Data Retention.

## What version5 does

Public `/trial` and `/health` make no provider request. Trial POST routes require the same test password, same-origin checks and bounded JSON as the private chat. The browser cannot substitute a store, source URL or arbitrary provider endpoint. The store ID is server configuration.

**Check index mapping** reads store status, lists the attached files and retrieves file metadata, using23provider reads for21files. It requires exactly21completed files with matching filenames/byte counts and no unexpected pagination or duplicates. This is a mapping/status audit, not a cryptographic hash of remote file contents. Search separately verifies every displayed returned chunk against pinned local native page text.

**Search trial** makes a store-read and a direct search request capped at10results, without generated answers or automatic retries. Unknown filenames or nonmatching chunks are omitted and reported; deduplicated results link to trusted viewer/PDF pages. Relevance scores are not confidence that a claim is true. Top results are not exhaustive. The full mapping audit is not repeated on every search; the UI requires a mapping check before enabling its search button.

No upload/delete/index-creation API is exposed through the Worker. No backend setup state, new credentials or provider resource IDs are stored in browser storage. The user can keep the index ID in Worker configuration. The shared testing password and per-request bounds are still private-trial controls, not public-launch authentication or distributed usage quotas.

## Validation and next steps

Passed29offline JavaScript tests:19existing chat checks plus10trial checks, including auth-before-provider access, fixed store scope, mapping mismatch failures, exact page content/hashes, candidate validation, duplicate handling, safe error reporting and no Responses-model call in trial mode. The ZIP was checked byte-for-byte against all21page payloads. The generated self-contained artifact was syntax-checked and imported to verify health/trial routing and fail-closed setup.

No real hosted retrieval calls, provider upload, indexing success, live answer quality or new browser UI QA are claimed. User setup/upload remains pending. After setup, verify version5health, both auth gates and mapping status. Then run the declared retrieval questions on hosted search, comparing source-page hits with the saved lexical baseline. Record missing/extra candidates without tuning expected answers after observing scores. Only after retrieval is evaluated should we add a generated multi-document answer path or expand the corpus.

## Reproduce locally

```text
python scripts/build-chatbot-collection.py
python scripts/build-chatbot-search-trial.py
node --test chatbot/tests/worker.test.mjs chatbot/tests/search-trial.test.mjs
python scripts/build-chatbot-prototype.py
```

## Official references

- https://developers.openai.com/api/docs/guides/retrieval
- https://developers.openai.com/api/docs/pricing
- https://developers.openai.com/api/reference/resources/files/methods/create
- https://developers.openai.com/api/reference/resources/vector_stores/methods/search
- https://developers.openai.com/api/docs/guides/your-data
