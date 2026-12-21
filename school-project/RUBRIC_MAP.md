# Assignment and rubric map

Professor-approved dataset substitution: DOJ Epstein Files instead of the assignment's suggested datasets.

| Requirement | Delivered evidence |
| --- | --- |
| Supervised classification | 53 opening pages; three genre targets; source-linked annotation CSV |
| Preprocessing/tokenization | Report section 4; `cleaned` and `words` in features.py; raw/cleaned comparison |
| Frequent-vocabulary bag of words | Training-only 500/1,000-word Boolean vocabularies; fixed lexical ties |
| NLTK Naive Bayes | Six feature configurations using NLTK NaiveBayesClassifier |
| Several experiments / feature sets | Seven learned-model configurations and majority baseline; comparison.csv |
| Combined feature function | `combined_features`: unigrams + bigrams + structural profile |
| New feature function | `structure_features`: ten measurements, 29 fixed Boolean thresholds; confirm against actual labs |
| Advanced task | Linear SVM comparison on the identical combined features, manually mapped to numeric arrays |
| No built-in text feature extraction | No CountVectorizer, TfidfVectorizer or built-in text vectorization pipeline |
| Cross-validation and reliability | Three fixed group-disjoint folds; memberships, imbalance table and limitations |
| Precision / recall / F1 / confusion matrix | Per-class metrics for every model in metrics.json; SVM table/matrix and model comparison in report |
| Error analysis | Report section 7; source IDs and plausible genre-boundary explanations; all predictions CSV |
| Reproducibility (20%) | Data, annotations, scripts, pinned dependencies, input hash, vocabularies and second-run verification |
| Correct analysis (50%) | Measured results, comparisons/ablations, source-family leakage controls, uneven-fold caveats; no population claims |
| Writing / conclusions (30%) | Full report with question, methods, tables, charts, findings, limitations and disclosure |

Student review still needed: course/name formatting if required, annotation spot-check, feature novelty against the actual labs, understanding of code/results and course assistance policy. No grade or full rubric compliance is guaranteed by this map. The report describes a bounded, exploratory dataset rather than pretending the full release was classified.
