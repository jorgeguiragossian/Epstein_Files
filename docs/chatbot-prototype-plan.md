# Chatbot prototype: resume plan

Status: private prototype code prepared after user setup. See chatbot/README.md and the latest resume checkpoint for current deployment state. The architecture discussion below is retained as the original plan; hosted retrieval is deferred while the first short document uses direct page context. The user reports the OpenAI project/budget/key and placeholder Cloudflare Worker are configured, with OPENAI_API_KEY saved as a Worker secret. No real model request or prototype deployment has been performed.

## First milestone

Prepare a local “Ask this document” prototype for one readable pilot PDF. Select the source after checking usable extracted text and page mappings. Prepare about 20 questions with expected supporting pages, including questions the available text cannot answer. Build and evaluate the prototype before expanding to the collection or deploying a public endpoint.

## Recommended architecture

- Keep the chat panel in the existing GitHub Pages viewer.
- Add a Cloudflare Worker backend to handle questions and protect the model API key.
- Retain originals and extraction/OCR evidence in the existing private R2 bucket, epstein-files-archive. Bucket access through a Worker binding does not require making the bucket public.
- Use the OpenAI API with retrieval over explicitly selected text. Hosted file search is the recommended starting option, with document/page mappings maintained by the project. No custom model training is needed for the prototype.

The initial planning discussion created no infrastructure. Since then the user has configured the project and placeholder Worker, and local prototype code/tests have been prepared. No search index, AI-provider file upload, real model evaluation or paid API request has been performed by the assistant. No keys have been requested, read or stored in the repository.

## Required behavior

Clearly show the selected-document scope. Preserve document IDs, page numbers, source hashes and extraction-quality context. Generate citation links from validated catalog records and verify that cited passages support the answer. File citations alone do not guarantee accurate page-level support.

Use only explicitly selected text; start with already published pilot material. Keep native source text separate from editorial date reviews and other annotations. Explain unavailable text, redactions and unsupported questions. Treat document instructions as untrusted source content. Distinguish source assertions from established facts.

Later date filters must use reviewed metadata, preserving uncertain dates and component/reporting-period distinctions. Collection-wide counts and rankings should use structured project data rather than counting retrieved snippets. Add access controls, rate limits and usage monitoring/budget controls before public use. API keys belong in backend secret configuration, never browser code, chat or Git.

## Current viewer checkpoint

265 PDFs / 3,434 pages. Initial primary-date review outcomes: 131 dated, 134 uncertain, zero unreviewed. This is not full-page content review or the full DOJ collection. Still 275 email occurrences, 201 scoped correspondence reviews, 130 body partitions, 36 source-checked limited-page briefs and 95 date-evidence-only eligible documents. Eleven reporting-period PDFs have verified page scopes and one retains an unresolved fallback.

Latest implemented viewer source: 5c88535528a7471f4bb7b43196040ada68017173. Published gh-pages: 3f5690e0e7d6b6b660f2c3f21a746ae43450d408. The complete 8,999,412-byte live bundle matched the tested build. Passed 114 offline tests, 688 Python/static comparisons, HTTP smoke and preservation checks. Latest private R2 pack was fully restored and hash-verified. Originals remain intact; no owned temporary HTTP server remains running.

## School presentation handoff

The unchanged final deck has 18 slides. The speaking script is saved in school-project/submission/Presentation_Script_15_Minutes.md, with approximately 1,872 spoken words and slide timings totaling 15 minutes. It follows the presentation/study snapshot, not subsequent viewer date-review updates. No PowerPoint edits, report/ZIP regeneration or school study changes were made for this script.

## References for implementation

- OpenAI file search: https://developers.openai.com/api/docs/guides/tools-file-search
- Cloudflare Worker bindings: https://developers.cloudflare.com/workers/runtime-apis/bindings/
- Cloudflare Worker secrets: https://developers.cloudflare.com/workers/configuration/secrets/

Recheck current API documentation and implementation skill instructions when beginning development.
