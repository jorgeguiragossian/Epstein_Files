# Classifying Opening-Page Genres in the Epstein Files

Jorge Guiragossian | NLP Final Project | Syracuse University IST 664 | December 2026

## Abstract

This study tested whether computer programs could sort pages from the publicly available DOJ Epstein Files into three categories: correspondence, such as emails and letters; legal records, such as court orders and warrants; and financial records, such as bank statements and account reports. The project had collected 265 PDF files, but this first experiment used a smaller, deliberately selected sample of readable opening pages representing these categories. It did not label or test all 265 files. Of 54 opening pages selected for review, one was excluded because its extracted text was too garbled. The remaining 53 pages were assigned AI-assisted labels: 21 correspondence, 18 legal and 14 financial. These labels describe only the opening page of each PDF and have not yet been independently checked by a human reviewer. The aim was to compare classification approaches and see whether giving a program more information improved its ability to choose the correct category. Seven versions of two types of classification program were compared with a simple rule that always chose the most common category in the training examples. Testing took place in three rounds, with different pages used for training and testing in each round. Every page was tested once on a program that had not learned from it, and closely related records were kept together to make the comparison fairer. The best-performing program, a linear support vector machine (SVM), correctly classified 43 of the 53 pages, or about 81%. Adding more information did not always improve the other programs. The small, deliberately selected sample and AI-assisted labels mean that further testing is needed before applying the approach to the full collection.

## 1. Research question and project context

Can hand-engineered lexical and structural features distinguish three opening-page genres, and does combining features improve upon bag-of-words Naive Bayes? A second question compares Naive Bayes with a linear margin classifier on the same combined features. Genre routing could help users browse the existing Epstein Files viewer, but no predictions from this study are deployed there.

The professor approved using the Epstein Files in place of the datasets named in the assignment. The submission addresses text classification, preprocessing, several feature experiments, a combined feature function, a custom structural feature function, cross-validation, precision/recall/F1, and an advanced classifier comparison. Code and annotations accompany the report. The structural profile is proposed as the new feature function beyond the reported regex/NLTK lab work; the student should confirm its distinction from specific lab examples.

## 2. Corpus, sampling and annotation

The frozen viewer snapshot contains 265 PDFs and 3,434 PDF pages. Screening the opening page found 150 with at least 60 alphabetic tokens, 32 with 20-59, and 83 with fewer than 20. These are text-availability thresholds, not an OCR quality guarantee. The full DOJ release and all documents in its 12 datasets are outside this experiment. The existing pilot was assembled incrementally and is not a probability sample.

Sampling was purposive: use text-adequate legal/financial candidates and a varied selection of correspondence. Of 20 routed legal candidates, an exhibit index and an intake report were omitted as outside the chosen genre boundary. All 15 financial candidates were screened; one account application (EFTA00083989) was excluded because its native extraction was dominated by garbled text. Twenty-one correspondence examples were selected across available source batches. The retained 53 pages comprise 21 correspondence, 18 legal and 14 financial examples, with 25 manually recorded source/style-family groups. Selection favors readable, identifiable genres and cannot establish collection-wide class prevalence.

## 3. Label definitions and evidence

| Class | Opening-page definition | Examples |
| --- | --- | --- |
| correspondence | Email chain, ordinary letter, or addressed internal agency communication | EFTA00005707; EFTA02212946 |
| legal | Court filing/order/warrant, transcript, regulation, or prosecution memorandum | EFTA01262895; EFTA00027884 |
| financial | Bank/portfolio statement, account form, or bank KYC due-diligence report | EFTA01280951; EFTA01294998 |

One example is PDF page 1 only, even when the PDF is a long or mixed packet. The labeling guide uses function for court-directed submissions: an ECF letter to a judge and an indictment-approval memorandum are legal. An email about litigation remains correspondence when its routing/message form is visible. This mixed form/function boundary is an intentional but imperfect annotation choice. Labels describe genre, not the truth of a document, wrongdoing, identities, or legal outcomes.

Codex performed the source-image and extracted-text review and recorded editorial target labels and rationales. This is AI-assisted, single-editor annotation; no independent human verification or inter-annotator agreement is claimed. Suggested routing labels were visible during review, so anchoring bias is possible. The student has not yet independently spot-checked the labels. Each retained row includes the DOJ PDF URL, PDF SHA-256, text SHA-256, page number, group and annotation rationale. The source render was consulted for genre, while only extracted text enters the classifier. Hidden text or redactions were not reconstructed.

## 4. Preprocessing and feature functions

RegexpTokenizer extracts alphabetic English tokens with optional internal apostrophes; tokens are lowercased. Raw features retain stopwords and production-footer tokens. Cleaned features remove EFTA/selected production prefix lines, standalone confidentiality/page-footer lines and URL-starting lines, then remove a fixed local English stoplist. Cleaning is deliberately conservative and incomplete; no stemming, lemmatization, pretrained embeddings or downloaded NLTK corpora are used. Numbers are absent from lexical tokens but remain available to structural measurements.

bag_of_words_features returns explicit Boolean presence/absence for the most frequent training tokens. Vocabulary sizes of 500 and 1,000 are compared. bigram_features adds the 500 most frequent adjacent token pairs; in cleaned runs these pairs are adjacent after stopword removal and are not necessarily adjacent in the source. Frequency ties are resolved lexically. Vocabulary selection occurs inside each training fold only.

The custom structure_features function computes ten measurements: nonempty line count, median line length, short-line fraction, digit fraction, currency-symbol fraction, uppercase fraction, lexical entropy, email-header line count, numbered-line count and token count. Fixed threshold comparisons produce 29 Boolean features. Examples include digit fraction >= 0.08, header lines >= 3, and lexical entropy >= 5. The complete fixed thresholds are in features.py. No threshold is learned from held-out pages. This profile captures layout/text-distribution cues rather than adding a list of class names.

combined_features merges selected unigram, bigram and structural dictionaries. Source IDs, dataset numbers, URLs stored as metadata, reviewed dates and group names are never passed as model metadata features. Raw text can still contain names and residual boilerplate, which may act as source/topic proxies. No built-in sklearn text vectorizer is used.

## 5. Experiments and evaluation protocol

Configurations were specified before obtaining scores: raw 1,000-word Naive Bayes; cleaned 500-word and 1,000-word Naive Bayes; cleaned 1,000 words plus 500 bigrams; cleaned words plus structure; the full combined Naive Bayes model; and a combined-feature linear SVM. NLTK NaiveBayesClassifier uses its default ELE smoothing. The SVM uses LinearSVC(C=1.0, max_iter=20000, random_state=1729) and a manually constructed matrix whose columns are sorted feature-dictionary keys. Explicit False values represent absence for both learners.

StratifiedGroupKFold uses three folds, shuffle=True and seed 1729. All configurations reuse exactly those splits. Memberships are saved before fitting. Related indictments, court forms, statements, KYC forms and conservative email families stay together. Four high-overlap opening-page pairs flagged in the audit lie within the recorded groups. One example per PDF prevents page-level leakage; training-only vocabularies prevent test vocabulary leakage. Grouping reduces obvious dependence but cannot guarantee all shared source boilerplate is isolated.

There are only four financial groups, including a nine-page statement family. The grouping constraint yields markedly uneven folds despite attempted stratification. The split was retained after seeing results, rather than trying seeds to improve scores. Every training and testing fold contains all three classes. C / F / L below means correspondence / financial / legal.

| Fold | Training C / F / L | Testing C / F / L | SVM macro-F1 |
| --- | --- | --- | --- |
| 1 | 5 / 10 / 16 | 16 / 4 / 2 | 0.623 |
| 2 | 18 / 5 / 10 | 3 / 9 / 8 | 0.734 |
| 3 | 19 / 13 / 10 | 2 / 1 / 8 | 0.911 |

Each page is predicted once out of fold. The main metric is macro-F1 computed from all 53 held-out predictions pooled together; it weights the three classes equally. Accuracy and support-weighted F1 are also reported. Precision = TP/(TP+FP), recall = TP/(TP+FN), and F1 = 2PR/(P+R), with zero for undefined values. Fold mean/SD uses the three fold macro-F1 values with sample SD (ddof=1); it is not a confidence interval and differs from pooled macro-F1. No significance claim, nested tuning or independent final test-set claim is made.

The majority baseline selects the most frequent training label in each fold, with lexical tie-breaking. It performs unusually poorly because training and testing class proportions shift sharply across grouped folds. Its 0.132 accuracy should not be mistaken for the 21/53 whole-sample majority prevalence, or used alone to argue that the learned models generalize well.

## 6. Results

| Experiment | Accuracy | Macro-F1 | Weighted F1 | Fold F1 mean / SD |
| --- | --- | --- | --- | --- |
| Training majority | 0.132 | 0.097 | 0.110 | 0.082 / 0.024 |
| NB raw 1000 words | 0.585 | 0.508 | 0.536 | 0.554 / 0.308 |
| NB clean 500 words | 0.642 | 0.560 | 0.591 | 0.602 / 0.259 |
| NB clean 1000 words | 0.509 | 0.452 | 0.474 | 0.521 / 0.307 |
| NB words + bigrams | 0.491 | 0.351 | 0.393 | 0.312 / 0.202 |
| NB words + structure | 0.585 | 0.508 | 0.536 | 0.554 / 0.308 |
| NB combined | 0.547 | 0.441 | 0.476 | 0.395 / 0.277 |
| SVM combined | 0.811 | 0.796 | 0.805 | 0.756 / 0.145 |

![model-comparison.png](../figures/model-comparison.png)

## 6. Results (continued)

The best Naive Bayes configuration was the cleaned 500-word model (macro-F1 0.560). At 1,000 words, cleaning reduced macro-F1 from 0.508 to 0.452; therefore cleaning did not universally help. Reducing the cleaned vocabulary to 500 improved performance. Adding bigrams to 1,000 cleaned words reduced macro-F1 to 0.351. Adding structure instead improved that 1,000-word baseline to 0.508, while the full combined NB model achieved 0.441. These are observed differences on this sample, not controlled evidence that any feature family is generally beneficial or harmful.

One plausible explanation is that sparse extra vocabulary and correlated bigrams add unstable evidence for Naive Bayes, whose conditional-independence assumption is imperfect. The combined SVM achieved 0.796 macro-F1 and 0.811 accuracy versus 0.441 and 0.547 for combined NB on the same feature dictionaries. This supports further investigation of the linear classifier for this bounded task; a larger independent evaluation is needed before choosing a production model. The SVM comparison does not isolate the benefit of structural features within SVM because no SVM ablation was run.

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| correspondence | 0.769 | 0.952 | 0.851 | 21 |
| financial | 1.000 | 0.571 | 0.727 | 14 |
| legal | 0.789 | 0.833 | 0.811 | 18 |

The per-class SVM table shows why accuracy alone is insufficient: financial recall is weaker than correspondence recall. Financial mistakes concentrate in held-out KYC sheets and some bank statements, rather than being spread evenly across genres. Pooled page metrics give large template families more weight than singleton genres; folds are not independent replicates.

## 7. Error analysis

![svm-confusion.png](../figures/svm-confusion.png)

Rows are editorial targets and columns predictions, ordered correspondence, financial, legal. The SVM made ten errors: one correspondence page predicted legal, six financial pages misclassified (three as legal and three as correspondence), and three legal pages predicted correspondence. The CSV records all out-of-fold predictions for every configuration, including correct cases.

| Page-1 source | Target -> SVM prediction | Interpretation |
| --- | --- | --- |
| EFTA01294998 / EFTA01296188 / EFTA01297550 | financial -> legal | All held-out bank KYC sheets; legal/compliance language and numbered instructions overlap with legal prose. |
| EFTA00005707 | correspondence -> legal | Addressed agency communication has investigative prose rather than typical email styling. |
| EFTA00039826 | legal -> correspondence | Court-directed ECF letter looks like correspondence; exposes the function/form boundary. |
| EFTA02857524 | legal -> correspondence | Prosecution memorandum has To/From routing; also tests the chosen genre boundary. |
| EFTA00009329 | legal -> correspondence | A transcript continuation lacks the typical court-title opening. |
| EFTA01285058 / EFTA01285834 / EFTA01288154 | financial -> correspondence | Statement openings contain names/address blocks; their statement family is wholly held out. |

These explanations are qualitative observations from the source forms, not causal feature-attribution tests. Error inspection did not trigger relabeling or re-running alternative seeds. Next steps would separate form from function in a hierarchical taxonomy, add independently labeled examples of the weak subgenres, and run predeclared ablations on a new held-out collection.

## 8. Reliability, limitations and responsible scope

The sample is small and purposely selected from an already nonrandom pilot. Only 53 opening pages and 25 groups are available, with just four financial groups. Large group sizes cause class-distribution shifts; a different source-family split could produce substantially different results. Readable opening pages are overrepresented, and excluded image/sparse pages are not modeled. Redaction, extraction errors, mixed packets, English-only tokenization and residual production cues further limit transfer.

Labels are single-editor AI-assisted decisions, not independently adjudicated ground truth. The source-image review improves traceability but does not remove annotation bias. The taxonomy mixes form and function for court submissions. The best observed configuration was identified using these same cross-validation results, so its score is not an unbiased final model-selection estimate. No population confidence intervals or statistical significance are claimed. The classifier does not detect allegations, identify victims, resolve names, establish guilt, or verify source assertions.

## 9. Reproducibility and deliverables

The submission includes all 53 extracted opening-page texts and annotation metadata, code, fixed splits, per-fold vocabularies, raw predictions, metrics, figures and this report. No private R2 credentials, original source PDFs, full OCR evidence store or full viewer database is needed to reproduce the study. Source hashes and DOJ URLs make the inputs traceable. The frozen parent snapshot SHA-256 is 68be343f3d6bef60c3ba43749ed315c6a9d26efb334ed17b0a985632f7f9ac5d; the sample CSV hash is recorded in results/provenance.json.

From the school-project directory, create a Python 3.12 environment, install requirements.txt, run python run_experiments.py, run python -m unittest discover -s . -p test_study.py, then python build_report.py. No NLTK corpus download or network is needed after dependency installation. The requirements and dependency lock record the measured environment. A second experiment run was compared byte-for-byte for deterministic results, vocabularies and predictions; verification details are recorded separately.

Measured runtime: Python 3.12.14; nltk 3.9.2, scikit-learn 1.7.2, numpy 2.5.5, scipy 1.18.1, matplotlib 3.10.7. Seeds, configurations, input hash, group counts and fold memberships are machine-readable. Tests check group separation, complete one-time held-out coverage, text hashes, prediction/metric consistency and isolation of a held-out-only sentinel token from the learned vocabulary.

## 10. Conclusions

This study turns the existing document viewer into a bounded, reproducible supervised NLP experiment. On the fixed grouped evaluation, a compact cleaned bag-of-words model was the strongest NB variant, while the combined linear SVM scored highest overall. More features were not automatically better. The most useful outcome is a traceable baseline and concrete failure modes for future data collection, rather than a claim of readiness for all Epstein Files documents.

## References and assistance disclosure

Primary data: U.S. Department of Justice, Epstein Library; per-document PDF URLs appear in data/labeled-pages.csv. Project repository: https://github.com/jorgeguiragossian/Epstein_Files. NLTK API: https://www.nltk.org/api/nltk.classify.naivebayes.html. Scikit-learn API: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html and https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html. Assignment and rubric supplied by the student: Final_Project.pdf and Grading_Rubric.pdf.

Assistance disclosure: Codex assisted with design, source-page annotation, code, experiment execution, analysis and drafting. Independent student validation is pending. Before submission, the student should understand the code, check annotations/results and feature novelty against their labs, and follow course disclosure rules.
