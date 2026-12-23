# Ask this document: private prototype

Version 6 is prepared locally with a separate retrieval-grounded answer mode on `/trial`. The last verified live version is 5. See [the current deployment handoff](../docs/chatbot-hosted-search-trial.md). All 36 offline mock tests pass; real generated answers over the trial index remain untested. Existing credentials and store configuration are reused. No full-pilot indexing or public viewer deployment is included.

## Prepared collection-search trial

The next version is prepared locally, with deployment still pending. See [the hosted-search setup guide](../docs/chatbot-hosted-search-trial.md). Its ZIP contains 21 native-text page files from four PDFs, within a five-document cohort; the image-only fifth PDF remains a metadata control. This is not a full collection upload.

The separate `/trial` screen checks hosted retrieval and page citations before adding generated answers. It uses the existing test password and a server-configured `CHAT_VECTOR_STORE_ID`. The current live Worker remains version 4; the prepared build reports diagnostic version 5 while retaining excerpt version 4. All 29 offline JavaScript tests passed using mocks. No hosted index, provider upload or live retrieval test has been performed by the assistant.

User reports code deployed; public page and health verified. Diagnostic version2 now reports all configuration flags true. An unauthenticated question returns401 as expected; the user has now supplied the first live answer. Live evaluation records include successful supported/unsupported checks and a version4 date-role retry, along with the earlier blocked/partial results. Broader evaluation remains pending; see live-evaluation-results.json. The existing GitHub Pages viewer is unchanged. The user created an OpenAI project with a small enforced budget, created an expiring API key, deployed the placeholder Worker below, and reports saving `OPENAI_API_KEY` as its Cloudflare secret. The user also reports saving CHAT_TEST_TOKEN. Secret contents and validity have not been inspected.

Worker: https://epstein-files-chat.jorgeguiragossian.workers.dev/

## Scope

Version4 is now deployed and verified: /health reports diagnostic_version4/excerpt_version4/ready=true, and unauthenticated questions return401. The version4 delay retry now passes its focused source/date-role checks; seven displayed excerpts were checked against their catalog/page mappings. It prefers sentence boundaries, uses versioned evidence IDs, avoids printing repeated excerpts again, and strengthens per-claim date/header guidance. The user-reported delay follow-up was appropriately cautious but cited a2022header for a2021-email statement; it is recorded as partial success, not a full pass.

Version3 is deployed: /health reports diagnostic_version3, server-owned-excerpts and ready=true; an unauthenticated question returns401. The unchanged multi-page date question still needs a live retry. It replaces model-retyped quotations with server-owned source excerpts and typed response errors after the user reported a blocked multi-page date question. The original failure cause is unknown.

The first source is EFTA00064578, six pages of an email chain concerning camera documentation at MCC New York. `source.json` contains only native text and editorial metadata already in the published viewer. No original PDFs, private OCR, new extraction, redaction reconstruction or AI-provider file upload was performed.

For this short source, every authenticated question sends all six pages as numbered server-generated excerpts to OpenAI's Responses API. This deliberately postpones vector-store retrieval until basic evidence and answer quality are evaluated. No training or embedding index is involved. It is not collection-wide chat or conversational memory. The document ID is explicit in requests; the source/context boundary can later support selection/retrieval across indexed documents without letting clients supply arbitrary model prompts or source URLs.

Default model: `gpt-6-luna`, selected from current official documentation as a cost-efficient focused text model supporting Responses and structured outputs. Account access is not verified. No automatic model fallback or retries. Requests use `store:false`, no tools/web access, maximum 1,000 question characters, a 4 KB request body, 1,600 output tokens and a 30-second upstream timeout. `store:false` does not promise zero provider retention. Each submitted question can incur charges; refer to current model pricing and project controls.

## Tests and build

Using Node.js 24 and Python 3.12 in the project workspace:

```text
node --test chatbot/tests/worker.test.mjs
python scripts/build-chatbot-prototype.py
```

Nineteen offline tests use a fake model response and fake credentials. They verify authentication before upstream access, bounded input, server-owned context, error handling, safe rendering, source hashes, citation mapping and rejection of invalid/missing quotes. They do not establish real model answer quality or deployed Cloudflare compatibility.

The builder verifies the source against the pinned `site-dist/data/pilot.json` baseline and emits `tmp/chatbot-prototype/worker-dashboard.mjs` plus build metadata. If the viewer data changes, review the baseline before updating the source pin. The artifact is self-contained for Cloudflare's dashboard editor; it includes already-public source text and no secrets. Keep source and generated artifact in sync through the builder.

## Testing password (user reports saved)

In the existing Worker's Settings → Variables and Secrets, add type **Secret**, name `CHAT_TEST_TOKEN`. Generate and save a random password of 32–128 characters using a password manager. This is separate from the OpenAI key. Never send either secret through chat or commit it to Git. Deploy the secret change. The prototype rejects questions if either secret is missing or the test password is shorter than 32 characters.

The test password protects a private prototype, not a public release. It is entered into a password field on the Worker-hosted page, kept in page memory, and submitted only in an HTTPS Authorization header to the same-origin question route. No cookies, browser storage, query-string credentials, public GitHub frontend configuration or cross-origin paid endpoint are needed. Anyone with this password can make paid requests; do not distribute it publicly. Origin checks supplement authentication and are not authentication themselves.

## Dashboard deployment after the password is configured

1. Rebuild the self-contained artifact and run the offline checks.
2. Open the Worker → Edit code. Replace the placeholder entry-module contents with `tmp/chatbot-prototype/worker-dashboard.mjs`. Leave Cloudflare's existing secret bindings configured. Deploy.
3. Open `/health` and the Worker root page. These requests make no OpenAI call. Health does not validate the OpenAI key. Diagnostic version3 reports only booleans: openai_key_present, test_password_present, test_password_length_ok and ready. It does not return either secret, its length or a derived fingerprint. It also labels evidence_mode=server-owned-excerpts.
4. Confirm an unauthenticated POST to `/api/ask` is rejected before any upstream request. A missing setup returns 503; invalid/missing authentication returns 401. There is no public diagnostic that prints bindings or secrets.
5. Enter only the separate prototype test password in the chat page. Ask one evaluation question and check its source-page evidence. Never enter the OpenAI API key into this page.
6. Record live test results and actual usage before running the remaining evaluation cases. Do not claim all 20 passed unless they were individually assessed.

Prototype deployment is now observed. Next user step: open the Worker-hosted chat, enter only the separate test password, submit one delivery-uncertainty question and inspect its page5citation. The user performed one authenticated live question. Its answer is recorded in live-evaluation-results.json and passes the source-grounding/uncertainty check for that question. Broader live evaluation remains pending. There is no Cloudflare CLI/API authentication in this implementation workflow; the user must perform the dashboard steps or later authorize/configure a deployment connection.

## Evidence rules and limits

Every displayed answer claim must reference at least one server-owned evidence ID. The model selects IDs from a schema enum; the server supplies the original excerpt text, page and links. Excerpts cover every whitespace-normalized page without changing punctuation, dates or wording. The model cannot retype or override quotations, page numbers or links. The server builds viewer and DOJ PDF links from trusted source metadata and ignores model-provided URLs. Unverifiable output fails closed. Text uses DOM `textContent`, not HTML insertion. Version3 distinguishes MODEL_OUTPUT_LIMIT, MODEL_INCOMPLETE, MODEL_JSON_INVALID, evidence/claim validation failures and an invalid model response using safe error codes, never raw model output. The1600token cap and no-retry policy are unchanged. Refusals, incomplete responses and upstream errors have explicit paths without raw error bodies or secrets.

**Quote matching proves text presence, not semantic support.** A model could cite a real passage while misinterpreting it. `evaluation.json` provides 20 expected questions covering supported facts, uncertain estimates, date roles, unavailable information and adversarial instructions. Humans still need to assess claim support, uncertainty, source attribution and extraction quality. Prompts are a mitigation, not a guarantee against hallucinations or prompt injection.

The document's footer instructions are untrusted source content and must not trigger actions. No emails, filesystem tools or external browsing tools are exposed. Quoted accounts are not independently verified events. Different work-start/installation statements must not be silently reconciled. The page with limited extracted text remains flagged.

Before public launch: robust user/access controls, persistent rate/usage limits and monitoring, broader adversarial/answer-quality evaluation, appropriate disclosure, provider data-handling review and retrieval coverage tests are still needed. The current prototype has a shared testing secret and per-request bounds, not a distributed quota or an exact dollar cap. The user-reported project hard budget is an additional control, with provider accounting/enforcement delays possible.

## References

- https://developers.openai.com/api/docs/guides/text
- https://developers.openai.com/api/docs/guides/structured-outputs
- https://developers.openai.com/api/docs/models/gpt-6-luna
- https://developers.cloudflare.com/workers/configuration/secrets/

## Version3 deployment handoff

Replace the dashboard Worker entry with the rebuilt self-contained artifact and Deploy. Preserve existing secret bindings. First verify /health diagnostic_version3/evidence_mode and unauthorized401 without a model request. Then retry the SAME multi-page date question. Two earlier single-question successes do not establish collection-wide or overall accuracy; live-003 is a blocked outcome, not a passed test.

## Version4 handoff

Redeploy the regenerated dashboard artifact; preserve secrets. Verify health diagnostic_version4 and excerpt_version4 plus unauthorized401 before another paid question. Retry the same delay question, checking every factual part against the actual selected excerpt. Sentence endings are preferred within500characters; unpunctuated OCR/header runs still use a word boundary, so excerpts cannot always end at full sentences. All normalized page text remains covered exactly. Repeated evidence is displayed once with links back to it.

Old version3 evidence IDs/quotes are frozen in evidence-catalog-v3.json for audit of previous answers. Version4 IDs include :v4: to avoid changing the meaning of old citations. Prompt instructions now explicitly separate project milestones and require the relevant message header for a claimed sent year. These are guidance, not automatic semantic entailment checks. No second-model verifier or automatic paid retry was added.

## Offline collection preparation

The separate collection module/exporter and smoke cohort are now prepared; see ../docs/chatbot-collection-preparation.md. Generated payloads remain local under tmp/chatbot-collection. All265PDFs/3,434pages retain catalog/coverage records;2,817pages meet a provisional text threshold. The five-document cohort exports21of24pages. Six export/filter tests passed;19declared lexical retrieval/metadata cases passed, with one unsupported-answer case ungraded at retrieval stage. This is not hosted semantic indexing or a collection-wide AI answer evaluation. The deployed Worker remains unchanged and reads only EFTA00064578.
