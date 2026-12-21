# Classifying Opening-Page Genres in the Epstein Files

Jorge Guiragossian | NLP Final Project | Syracuse University IST 664 | December 2026

## Abstract

This study tested whether computer programs could sort pages from the publicly available DOJ Epstein Files into three categories: correspondence, such as emails and letters; legal records, such as court orders and warrants; and financial records, such as bank statements and account reports. The project had collected 265 PDF files, but this first experiment used a smaller, deliberately selected sample of readable opening pages representing these categories. It did not label or test all 265 files. Of 54 opening pages selected for review, one was excluded because its extracted text was too garbled. The remaining 53 pages were assigned AI-assisted labels: 21 correspondence, 18 legal and 14 financial. These labels describe only the opening page of each PDF. The aim was to compare classification approaches and see whether giving a program more information improved its ability to choose the correct category. Seven versions of two types of classification program were compared with a simple rule that always chose the most common category in the training examples. Testing took place in three rounds, with different pages used for training and testing in each round. Every page was tested once on a program that had not learned from it, and closely related records were kept together to make the comparison fairer. The best-performing program, a linear support vector machine (SVM), correctly classified 43 of the 53 pages, or about 81%. Adding more information did not always improve the other programs. The small, deliberately selected sample and AI-assisted labels mean that further testing is needed before applying the approach to the full collection.

## 1. Research question and project context

Can hand-engineered lexical and structural features distinguish three opening-page genres, and does combining features improve upon bag-of-words Naive Bayes? A second question compares Naive Bayes with a linear margin classifier on the same combined features. Genre routing could help users browse the existing Epstein Files viewer, but no predictions from this study are deployed there.

The submission addresses text classification, preprocessing, several feature experiments, a combined feature function, a custom structural feature function, cross-validation, precision/recall/F1, and an advanced classifier comparison. Code and annotations accompany the report.

## 2. How the study sample was selected

The project collection contained 265 PDF files. Many opening pages were images or had little usable text; an initial check identified 150 with enough text to consider for this experiment. To keep this first study manageable, 54 opening pages were deliberately selected to include examples of correspondence, legal records and financial records. One financial page was excluded because its extracted text was too garbled, leaving 53 pages from 53 different PDFs. AI-assisted review assigned each page its category. The other files were not part of the classification test.

The final sample contained 21 correspondence pages, 18 legal pages and 14 financial pages. These counts were unequal because the study used a deliberately chosen selection of suitable examples, rather than selecting the same number from each category. Overall accuracy can hide weaker performance on a smaller category, so the study also reported results for each category and used a summary score that gave all three categories equal weight. This helps make the comparison fairer, but it does not remove the need for a larger, more balanced sample. These counts do not show how common each category is in the full DOJ collection.

## 3. Label definitions and evidence

| Class | Opening-page definition | Examples |
| --- | --- | --- |
| correspondence | Email chain, ordinary letter, or addressed internal agency communication | EFTA00005707; EFTA02212946 |
| legal | Court filing/order/warrant, transcript, regulation, or prosecution memorandum | EFTA01262895; EFTA00027884 |
| financial | Bank/portfolio statement, account form, or bank Know Your Customer screening report | EFTA01280951; EFTA01294998 |

One example is PDF page 1 only, even when the PDF is a long or mixed packet. The labeling guide uses function for court-directed submissions: an ECF letter to a judge and an indictment-approval memorandum are legal. An email about litigation remains correspondence when its routing/message form is visible. This mixed form/function boundary is an intentional but imperfect annotation choice. Labels describe genre, not the truth of a document, wrongdoing, identities, or legal outcomes.

Codex performed the source-image and extracted-text review and recorded editorial target labels and rationales. This is AI-assisted, single-editor annotation; no independent human verification or inter-annotator agreement is claimed. Suggested routing labels were visible during review, so anchoring bias is possible. The student has not yet independently spot-checked the labels. Each retained row includes the DOJ PDF URL, PDF SHA-256, text SHA-256, page number, group and annotation rationale. The source render was consulted for genre, while only extracted text enters the classifier. Hidden text or redactions were not reconstructed.

## 4. Preparing the text and choosing useful clues

First, NLTK split each page into words. I changed words to lowercase so that forms such as "Bank" and "bank" counted as the same word. I then compared versions with and without extra cleaning. Cleaning removed common words such as "the" and "and", along with selected document stamps, footers and web-address lines. The aim was to reduce noise and help the algorithm focus on clues to document type; testing showed whether this actually helped.

The first feature function, bag_of_words_features, recorded whether each of the 500 or 1,000 most common training words appeared on a page. Comparing these vocabulary sizes tested whether extra words helped or added noise. A second function, bigram_features, added 500 common word pairs to capture clues that single words might miss. In cleaned text, these pairs were formed after common words were removed. Each vocabulary was chosen using training pages only, so test pages could not influence what the program learned.

The custom structure_features function looked beyond word choice. It measured ten text patterns, including line length, use of numbers and currency symbols, and email headings such as "From:". These may help distinguish a bank statement from an email or a court document. The measurements became 29 yes/no clues using rules fixed before testing. The full rules are in features.py.

Finally, combined_features brought the word, word-pair and structure clues together to test whether they worked better in combination. These feature functions were written explicitly rather than supplied by an automatic text-conversion tool. Separately stored document IDs, category labels and review notes were not used as clues. Names and some repeated wording remained in the page text and could still affect predictions.

## 5. How the classification approaches were tested

I compared two types of classifier: Naive Bayes (NB), which learns how strongly words and other clues are associated with each category, and a linear support vector machine (SVM), which learns boundaries between categories. I tested six NB versions and one SVM version. The settings were fixed before testing; the code records the exact values.

| Version | Clues used |
| --- | --- |
| NB raw 1000 words | 1,000 common words, without extra cleaning |
| NB clean 500 words | 500 common words after cleaning |
| NB clean 1000 words | 1,000 common words after cleaning |
| NB words + bigrams | 1,000 cleaned words plus 500 word pairs |
| NB words + structure | 1,000 cleaned words plus text-pattern clues |
| NB combined | Cleaned words, word pairs and text-pattern clues |
| SVM combined | The same combined clues used by NB combined |

All seven versions used the same three training/testing rounds. Each page was tested once using a classifier trained on the other pages. Closely related records, such as repeated bank-statement forms, stayed together so that the classifier could not learn from one copy and be tested on a similar one. This produced unequal round sizes: 31 training / 22 test pages, 33 / 20, and 42 / 11. Every round included all three categories. C / F / L below means correspondence / financial / legal.

| Fold | Training C / F / L | Testing C / F / L | SVM macro-F1 |
| --- | --- | --- | --- |
| 1 | 5 / 10 / 16 | 16 / 4 / 2 | 0.623 |
| 2 | 18 / 5 / 10 | 3 / 9 / 8 | 0.734 |
| 3 | 19 / 13 / 10 | 2 / 1 / 8 | 0.911 |

The main score, macro-F1, balances two questions: how often a category prediction is correct (precision), and how many pages in that category the classifier finds (recall). It gives each category equal weight. Accuracy measures the share of all pages classified correctly. Section 6 compares all seven versions using these measures. Comparing the two combined versions also tests the classifiers using identical clues.

Related groups varied in size, so the results can change with the mix of pages in each round. The round-to-round spread is reported as SD, or standard deviation; it is not a confidence interval. I kept the original rounds rather than changing them to improve the scores. There was no additional, separate final test set.

For context, a simple baseline always chose the most common training category. It scored poorly because the category mix differed between training and testing. Its low score alone does not establish that the other approaches will work well on new collections.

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

More information did not automatically lead to better results. The strongest Naive Bayes version used 500 common words after cleaning, with a macro-F1 score of 0.560. Using a larger vocabulary or adding word pairs did not improve on that result. Text-pattern clues helped one version, but combining every type of clue still performed worse than the simpler 500-word version. Extra clues may have added noise in this small sample, although this test does not establish the cause.

The SVM performed best overall, correctly classifying 43 of 53 pages, or about 81%. It also beat Naive Bayes when both used exactly the same combined clues: 43 correct pages versus 29. This makes SVM a promising choice for further testing. However, only one SVM version was tested, so the study cannot show which of its clue types contributed most to its success. A larger, separate sample is needed to check whether the advantage holds.

| Class | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| correspondence | 0.769 | 0.952 | 0.851 | 21 |
| financial | 1.000 | 0.571 | 0.727 | 14 |
| legal | 0.789 | 0.833 | 0.811 | 18 |

The table shows where the SVM succeeded and struggled. It correctly identified 20 of 21 correspondence pages, 15 of 18 legal pages and only 8 of 14 financial pages. In other words, its overall 81% accuracy hides a weaker result for financial records. "Support" is the number of test pages in each category. Precision measures how often a category prediction was correct; recall measures how many pages in that category were found; F1 balances the two.

The financial mistakes involved three Know Your Customer forms, which banks use to screen customers, and three bank statements. Repeated statement forms also account for a large share of the small financial sample, so these results should not be treated as a broad test of all financial records. The three testing rounds reused training pages and are not three independent studies.

## 7. Error analysis

![svm-confusion.png](../figures/svm-confusion.png)

Rows are editorial targets and columns predictions, ordered correspondence, financial, legal. The SVM made ten errors: one correspondence page predicted legal, six financial pages misclassified (three as legal and three as correspondence), and three legal pages predicted correspondence. The CSV records all out-of-fold predictions for every configuration, including correct cases.

| Page-1 source | Target -> SVM prediction | Interpretation |
| --- | --- | --- |
| EFTA01294998 / EFTA01296188 / EFTA01297550 | financial -> legal | All three bank Know Your Customer forms; legal/compliance language and numbered instructions overlap with legal prose. |
| EFTA00005707 | correspondence -> legal | Addressed agency communication has investigative prose rather than typical email styling. |
| EFTA00039826 | legal -> correspondence | Court-directed ECF letter looks like correspondence; exposes the function/form boundary. |
| EFTA02857524 | legal -> correspondence | Prosecution memorandum has To/From routing; also tests the chosen genre boundary. |
| EFTA00009329 | legal -> correspondence | A transcript continuation lacks the typical court-title opening. |
| EFTA01285058 / EFTA01285834 / EFTA01288154 | financial -> correspondence | Statement openings contain names/address blocks; their statement family is wholly held out. |

Reviewing the misclassified pages suggests possible reasons for the mistakes, but it does not prove why the classifier made them. I kept the original labels and test groups rather than changing them to improve the scores. Future work could distinguish what a document looks like from what it is used for, add more independently labeled examples of the types the classifier struggled with, and test each type of clue separately on new pages.

## 8. What the results can and cannot tell us

This small test used 53 deliberately selected opening pages, not a random sample of the full Epstein Files. Related records stayed together in 25 groups, with financial records coming from just four groups. This made testing fairer but produced an uneven mix of categories across rounds. Different test groups could produce different results. Because the study favored readable pages, the scores do not show how well the classifiers handle image-only pages, garbled text or entire long PDFs. Redactions and non-English material could also cause difficulties.

AI-assisted labels could contain mistakes, and some category boundaries were open to interpretation. For example, a court-submitted letter was labeled legal because of its purpose, despite looking like correspondence. The strongest classifier was selected using these same test results, so it needs a further check on new pages. These scores describe this sample and do not establish performance across the full release. The task sorts pages by document type; it does not verify their contents or draw conclusions about anyone named in them.

## 9. How to repeat the study

The submission ZIP includes the 53 page texts, their labels, the Python code, results, charts and this report. No original PDFs or private accounts are needed. To repeat the study:

1. Unzip the submission and open the Epstein_NLP_Final_Project folder in a terminal.

2. Follow README.md to set up a Python 3.12 environment. Use that environment for the commands below.

3. Install the required packages: python -m pip install -r requirements-lock.txt

4. Run the classification experiments: python run_experiments.py. This saves the predictions and scores in the results folder.

5. Check the study files and testing setup: python -m unittest discover -s . -p test_study.py

6. Rebuild the charts, report and submission ZIP: python build_report.py

After package installation, the study runs offline. A second run reproduced the scores and predictions exactly.

[Download the submission ZIP from the public GitHub repository.](https://github.com/jorgeguiragossian/Epstein_Files/raw/refs/heads/main/school-project/submission/Epstein_NLP_Final_Project.zip)

## 10. Conclusions

This study compared seven approaches to sorting 53 opening pages into correspondence, legal and financial records. The SVM performed best, correctly classifying 43 pages, or about 81%. The strongest Naive Bayes version used 500 common words after cleaning. Adding more words or clues did not always improve results, showing why simpler and more complex approaches both need testing.

The main challenges were unreadable text, repeated document formats and pages that could fit more than one category. Future work should use a larger, more varied sample, have people check the labels, and test the strongest approach on new documents. Financial records need particular attention because they were the hardest category to identify.

Separately, the Epstein Files viewer, which I built to help users explore the collection, uses NLP techniques to process and organize the 265-PDF sample: [Open the viewer](https://jorgeguiragossian.github.io/Epstein_Files/).

## References and assistance disclosure

1. [U.S. Department of Justice: Epstein Library](https://www.justice.gov/epstein). Primary source collection.

2. [Epstein Files project repository](https://github.com/jorgeguiragossian/Epstein_Files). Study code and submission files.

3. [Study texts, labels and source-document links](https://github.com/jorgeguiragossian/Epstein_Files/blob/main/school-project/data/labeled-pages.csv). The 53 opening-page inputs and their annotations.

4. [NLTK: Naive Bayes classifier documentation](https://www.nltk.org/api/nltk.classify.naivebayes.html).

5. [Scikit-learn: StratifiedGroupKFold documentation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html). Grouped training/testing splits.

6. [Scikit-learn: LinearSVC documentation](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html). Linear support vector machine classifier.

7. Course materials: Final_Project.pdf and Grading_Rubric.pdf. Provided for this project; no public link.

Assistance disclosure: Codex assisted with design, source-page annotation, code, experiment execution, analysis and drafting.
