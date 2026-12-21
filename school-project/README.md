# NLP final project submission

Research question: distinguish **correspondence, financial and legal opening pages** using engineered text features. This is an isolated school study; it does not change the live viewer.

Start with [submission/Final_Report.pdf](submission/Final_Report.pdf). The upload bundle is [submission/Epstein_NLP_Final_Project.zip](submission/Epstein_NLP_Final_Project.zip).

The approved presentation is [submission/Epstein_Files_NLP_Presentation.pptx](submission/Epstein_Files_NLP_Presentation.pptx), exported from the final edited deck. It covers the viewer and the classification study and includes speaker notes and editable charts.

## Standalone Jupyter notebook

[submission/Epstein_Files_Classifier.ipynb](submission/Epstein_Files_Classifier.ipynb) contains the full classifier study: embedded data, EDA, preprocessing, feature functions, grouped training/testing, all model comparisons, error analysis and reproducibility checks. It includes executed outputs and eight charts. It needs no original PDFs, repo checkout, helper scripts or network after package installation.

Open it in Jupyter or VS Code, select a Python 3.12 kernel and choose **Restart Kernel and Run All**. The optional installation cell lists the required modeling packages. `requirements-notebook.txt` also includes the tools used to build and execute it. Labels describe opening-page genre and come from AI-assisted editorial review.

To regenerate the executed notebook from the frozen repository inputs: `python build_notebook.py --execute --update-zip`. This updates the notebook and submission ZIP without changing the reviewed report or presentation. The notebook reproduces the original predictions, not just the rounded summary scores.

## Reproduce

Use Python 3.12. The recorded run used Python 3.12.14 on Windows. From this directory:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-lock.txt
.venv/Scripts/python run_experiments.py
.venv/Scripts/python -m unittest discover -s . -p test_study.py
.venv/Scripts/python build_report.py
```

On macOS/Linux substitute `.venv/bin/python`. `requirements.txt` lists direct dependencies; `requirements-lock.txt` records the tested transitive versions. No NLTK corpus downloads, private PDFs, credentials or network access are needed after installing dependencies. Plotting and report generation are optional for reproducing the classifier scores.

For a second run, use `python run_experiments.py --output ../second-run` and `python verify_reproduction.py ../second-run`. The supplied verification records byte-identical results across two executions in the measured runtime; a new platform/library environment has not been tested.

## Inputs and outputs

- `data/labeled-pages.csv`: all 53 input texts with editorial labels, page numbers, source PDF URLs/hashes, text hashes, groups and rationales. One opening page per PDF.
- `data/review-queue.csv`: 54 reviewed candidates, including the one excluded garbled-text application.
- `data/readiness.json`, `corpus-inventory.csv`, `duplicate-candidates.csv`: frozen audit of the 265-PDF / 3,434-page parent pilot. Routing suggestions are not target labels.
- `features.py`: explicit bag-of-words, bigram, custom structural and combined feature functions.
- `run_experiments.py`: training-only vocabularies, three grouped folds, six NLTK Naive Bayes feature configurations, one combined linear SVM, and a training-majority baseline. No built-in text vectorizer.
- `results/`: fixed fold membership, per-fold vocabularies, all predictions, aggregate/per-class/per-fold metrics, provenance and reproduction verification.
- `figures/` and `submission/`: charts, editable report, PDF and upload ZIP.
- `LABELING_GUIDE.md`: annotation rules and boundary decisions. `RUBRIC_MAP.md`: assignment checklist.

The archive contains the reproducible study, not the original PDFs or private source review sheets. Optional repository-only `audit.py`, `prepare_sample.py` and `finalize_annotations.py` document initial preparation and require the original viewer/private snapshot. They are not needed to rerun the study. Do not regenerate the annotation queue over reviewed decisions.

## Findings and limits

Best observed NLTK NB: cleaned 500 unigrams, pooled macro-F1 **0.560**, accuracy **0.642**. Combined linear SVM: macro-F1 **0.796**, accuracy **0.811**. These are exploratory results on one fixed grouped split, with no independent final test set. Larger/combined feature sets did not consistently help NB.

Annotation is **AI-assisted editorial source review by Codex**, not independent human ground truth. The 53 pages were purposively selected, not randomly sampled. The 25 source/style groups produce uneven folds, with only four financial families. These scores do not estimate performance on the entire DOJ release. No claim about guilt, identities or factual truth follows from genre labels.

Before submission, the student should read and understand the code/report, spot-check annotations using their source URLs, confirm the custom feature is distinct from the specific labs, add any course identification required by the instructor, and follow the course's assistance-disclosure rules. The report explicitly discloses Codex's role.
