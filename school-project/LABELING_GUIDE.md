# Opening-page genre labeling guide

Research question: Can manually engineered text and structure features distinguish correspondence, legal records, and financial records from the opening page of a DOJ Epstein Files pilot PDF?

One example is **PDF page 1**, not every page or the entire packet. This bounded unit is feasible for the submission deadline and prevents a long compilation from contributing dozens of nominally independent examples. Source PDF identity, opening-page hash, and page number accompany every label. Labels describe form/function, not truth, wrongdoing, identities, sentiment, or legal outcomes.

## Classes

- **correspondence:** An email, forwarded email chain, ordinary letter, or addressed internal agency communication. Formal legal declarations/certifications and court submissions are legal. A document containing a passing email address or quoted message is not automatically correspondence.
- **legal:** A court filing/order/warrant, transcript, regulation extract, or explicitly identified legal/grand-jury presentation. A clear cover identifying that genre qualifies even if later exhibits have other formats. This does not authenticate the record or its assertions.
- **financial:** A bank/brokerage statement, financial-account form, financial transaction report, or bank due-diligence/KYC research report. Investigative call logs are not financial merely because they contain numbers.

Boundary decisions: a letter submitted BY ECF to a judge is legal by function (EFTA00039826). A prosecution memorandum seeking approval for an indictment is legal (EFTA02857524). An email discussing a legal matter or containing memo notes remains correspondence when email routing and message form are visible (EFTA02731729). These choices introduce some form/function ambiguity, which is acknowledged in error analysis.

## Exclusions and ambiguity

Exclude image-only/sparse pages, pages dominated by unusable OCR, generic folders/evidence labels, and unrelated genres. Mark ambiguous opening pages or independently collaged genres `exclude_ambiguous`; do not force them into one of the three classes. The first-page unit does not assert that every later packet page has the same genre. Do not recover hidden text or infer identities from photographs/redactions.

Routing suggestions in the inventory are **not labels**. Review each selected source opening page and its native text, record the decision/rationale/reviewer, and exclude unreadable examples. Automated heuristics must not supply the target labels used to evaluate themselves.

## Overlap and splits

Keep exact copies, highly similar opening pages, repeated statement templates and closely related source families together. Review overlap candidates: shared court boilerplate alone may be a false positive, but substantial repeated content must not cross evaluation folds. Record the final group ID before evaluating any feature configuration. Never split pages from one PDF across folds. The same fixed grouped folds must be used for every experiment.

## Deadline scope

Use a small source-reviewed subset with all three classes, and explicitly report purposive selection and exclusions. This is an exploratory pilot experiment; it does not estimate performance on all DOJ datasets. Do not treat selected balanced class proportions as the underlying collection's prevalence. The professor's approval covers using this dataset; the remaining classification/feature/evaluation/report requirements still apply.

## Completed annotation provenance

Codex performed one AI-assisted editorial review of all 54 selected opening-page source renders and their extracted text. 53 were retained; EFTA00083989 was excluded for unusable native extraction despite an identifiable financial source image. No independent human annotation or agreement statistic is claimed. Routing suggestions were visible to the reviewer, so anchoring bias remains possible. The student's independent spot-check is pending. Each decision is recorded in review-queue.csv; labeled-pages.csv contains the 53 retained inputs and source hashes.

Grouping is deliberately conservative: all nine Deutsche Bank statement openings share a group; three KYC sheets share a group; related court forms, indictments and transcripts share source-family groups. Five private email exports share a style-family group and five related referral emails share a topic/source-family group. Remaining singleton IDs are group metadata only. The 25 groups reduce obvious overlap; they do not prove all hidden dependence has been removed.
