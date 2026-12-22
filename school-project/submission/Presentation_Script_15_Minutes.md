# Presentation speaking script

Based on the final 18-slide Epstein Files NLP presentation. Target: about 15 minutes at a measured pace, including brief pauses to point to charts. Slide headings, timestamps and bracketed directions are not spoken. The viewer and study figures follow the presentation snapshot; no deck changes are required.

## Slide 1 — The Epstein Files | 0:00–0:35

Hi everyone. My project looks at how natural language processing, or NLP, can help organize a large collection of documents.

I used a sample from the Department of Justice’s publicly available Epstein Files. I built a website for exploring those files, then used part of that collection for a classification experiment.

The question was straightforward: can a computer recognize whether a page contains correspondence, a legal record or a financial record? And what information helps it make that decision?

## Slide 2 — Table of contents | 0:35–0:55

I’ll start with the viewer and explain how I collected and processed the documents.

Then I’ll walk through the smaller sample used for the experiment, how I tested the classifiers, and what the results showed.

I’ll finish with the main challenges and what I would improve next.

## Slide 3 — The viewer makes 265 PDFs searchable | 0:55–2:00

The viewer contains a selected sample of 265 PDF files, covering 3,434 pages. This is a pilot collection from the larger DOJ release.

I downloaded the files through the browser using their DOJ source links. I checked the downloads and recorded a digital fingerprint for each file. That fingerprint helps me check whether a file has changed as it moves through the project.

The original PDFs and extraction evidence are stored in a private Cloudflare R2 archive. GitHub holds the project code, source records and the reviewed text used by the public website.

This arrangement means the archive does not have to live entirely on my laptop.

The viewer lets users search the extracted text and follow links back to the source documents and specific pages.

## Slide 4 — Text tools work alongside source review | 2:00–3:10

Getting a PDF onto a website is only the beginning. The next challenge is making its contents usable.

Some PDFs contain readable text. Others are scanned images, where text recognition can produce missing words or mistakes.

I used pattern matching to find possible dates and email fields, along with selected name phrases. I also split text into words and counted them for search and word clouds.

Email parsing helps separate message headings from quoted material. That matters because one email can appear inside several other documents. Its repeated appearance does not automatically mean several separate messages were sent.

The viewer also includes prepared briefs with links to their supporting pages.

The challenges on the right explain why source review matters. A date might describe an earlier event. A PDF might combine several records. The software’s findings need to remain connected to the evidence.

## Slide 5 — Can a classifier recognize document type? | 3:10–3:50

The classification study is a separate experiment using material from the viewer.

I wanted to sort opening pages into three categories: correspondence, legal records and financial records.

For example, an ordinary email would be correspondence. A court order would be legal. A bank statement would be financial.

The experiment asked which approach worked best and whether adding more clues improved its predictions.

Each example was only the first page of a PDF. A prediction about that page would not necessarily describe every page in a long packet.

## Slide 6 — From 265 PDFs to 53 testable opening pages | 3:50–4:45

This slide explains how the collection became the study sample.

I started with 265 PDFs. An initial check found 150 opening pages with enough extracted text to consider for the experiment.

From those, I deliberately selected 54 pages to include examples of the three categories. One financial page had text that was too garbled to use, leaving 53 pages from 53 different PDFs.

Those pages received AI-assisted category labels, which became the answers the classifiers were trying to predict.

So the experiment did not label or test all 265 documents. It tested a smaller, deliberately chosen sample of readable opening pages. That makes the project manageable, but it also limits how broadly I can apply the results.

## Slide 7 — The sample has unequal category sizes | 4:45–5:20

[Point to the bars.]

The final sample had 21 correspondence pages, 18 legal pages and 14 financial pages.

Those counts matter. A classifier could look reasonably good overall while struggling with the smallest category.

I therefore looked at results for each category as well as the overall result. I also used a score that gives each category equal weight.

These numbers describe the selected study sample. They do not tell us how common each document type is across the full DOJ collection.

## Slide 8 — Preparing words reduces avoidable variation | 5:20–6:15

Before training the classifiers, I prepared the text.

First, I split each page into words and changed them to lowercase. That lets the program treat “Bank” with a capital B and “bank” with a lowercase b as the same word.

I also compared versions with and without extra cleaning. Cleaning removed common words such as “the” and “and,” along with selected stamps, footers and web-address lines.

The example shows how that leaves a smaller set of words that might help identify document type.

I then added other kinds of clues, including word pairs and patterns such as email headings, numbers and currency symbols.

The experiments tested whether those changes actually helped. Cleaning was something to evaluate, rather than assume would improve every result.

## Slide 9 — Seven versions test which clues help | 6:15–7:25

I compared two types of classifier: Naive Bayes and a support vector machine, or SVM.

Naive Bayes learns which clues tend to appear in each category. An SVM learns boundaries that help separate the categories based on those clues.

I tested six versions of Naive Bayes. The first used 1,000 common words without extra cleaning. Other versions used cleaned words, a smaller vocabulary, word pairs or text-pattern clues.

Those text patterns included things like line length, the amount of numerical text and email headings. A financial statement might have a different pattern from an ordinary letter.

The combined version brought the different clues together.

Finally, I gave exactly that same combined information to the SVM. That comparison let me examine whether changing the classification method helped when the input clues stayed the same.

## Slide 10 — Every page gets one turn in the test set | 7:25–8:40

To evaluate a classifier, I needed to test it on pages it had not learned from.

I used three rounds. In each round, some pages were training examples, with their labels available to the classifier. The remaining pages were test examples, whose labels were kept back for checking the predictions.

The rounds used 31 training pages and 22 test pages, then 33 and 20, and finally 42 and 11.

The sizes differ because closely related records stayed together. For example, I avoided training on one bank statement and testing on a very similar statement from the same family. That could make the task look easier than it really was.

Every page appeared in testing once. All seven versions used the same rounds, and the vocabulary came only from the training pages in each round.

There was no additional final test set, so the strongest result still needs checking on new documents.

## Slide 11 — Accuracy alone can hide missed categories | 8:40–9:30

I used several measures to understand the predictions.

Accuracy asks how many pages received the correct category overall.

Precision looks at the predictions within a category. If the program calls something financial, how often is that correct?

Recall starts with the actual financial pages and asks how many the program successfully found.

Macro-F1 brings precision and recall together and gives each category equal weight. That made it useful for comparing models when the category sizes were different.

These measures answer different questions. A program can be careful about choosing a category and still miss many pages that belong in it.

## Slide 12 — The combined SVM scores highest | 9:30–10:35

[Pause briefly and point to the comparison chart.]

The combined SVM performed best in this experiment. It correctly classified 43 of the 53 pages, which is about 81 percent accuracy. Its macro-F1 score was about 0.80.

The strongest Naive Bayes version used 500 cleaned words. Its macro-F1 score was 0.56.

One of the main findings is that more information did not automatically produce better results.

Increasing the cleaned vocabulary to 1,000 words did not beat the smaller version. Adding word pairs also failed to improve it. Combining every type of clue still performed worse than the simpler 500-word Naive Bayes version.

Extra clues may have added noise in this small sample. That is a possible explanation, rather than something this experiment proves. The results show why a simpler approach deserves testing alongside a more complicated one.

## Slide 13 — The same clues give different results | 10:35–11:15

This comparison focuses on the two combined versions.

Both received the same kinds of information: individual words, word pairs and text patterns.

The combined Naive Bayes model correctly classified 29 pages. The SVM correctly classified 43. That is 14 additional correct predictions using the same input clues.

This suggests the classification method itself made a meaningful difference in this sample.

However, I tested only one SVM version. I cannot tell from this comparison which of its clue types contributed most to its performance.

## Slide 14 — Financial pages cause most of the mistakes | 11:15–12:00

Looking at each category gives a more useful picture than the overall 81 percent result.

The SVM correctly identified 20 of 21 correspondence pages and 15 of 18 legal pages. For financial records, it identified only 8 of 14.

So financial records were the main weakness.

Another detail matters here: every page the SVM called financial was actually labeled financial. But it failed to recognize six other financial pages.

That is the difference between precision and recall. Its financial predictions were accurate when it made them, but it missed a substantial share of the financial category.

## Slide 15 — Different document types can look alike | 12:00–13:05

[Point to the diagonal cells, then the financial row.]

This table shows where the correct predictions and mistakes occurred. Correct predictions run down the diagonal. The other cells show pages assigned to a different category.

The SVM made ten errors overall. Six involved financial pages: three were called correspondence and three were called legal.

Reviewing those pages suggested some possible reasons.

Bank customer-screening forms contain compliance language that can resemble legal writing. Some bank-statement openings have prominent names and address blocks that can resemble correspondence.

There were also court documents that looked like letters or used “To” and “From” headings.

This raises a labeling question: should a court-submitted letter be classified by its appearance or by its purpose? I used its legal purpose, but that choice creates a difficult boundary. These observations help explain where to investigate next, without proving why each prediction happened.

## Slide 16 — Next steps focus on stronger evidence | 13:05–14:00

For the classifier, the next step is a larger and more varied sample, especially more kinds of financial records.

I would also have people check the labels and clarify cases that could reasonably fit more than one category.

The strongest approach needs testing on new pages that were not involved in choosing it. Testing the clue types separately within the SVM would also help show which ones are useful.

The viewer has a separate development path. I want to expand its document coverage in reviewed batches while keeping source links and page-specific date evidence visible.

The current study tells me where to focus that work. It does not establish that the classifier is ready to sort the full collection reliably.

## Slide 17 — Explore the viewer and repeat the study | 14:00–14:35

The viewer is publicly available at the link on this slide. Users can explore the pilot, search its text and follow source citations.

The classification study is also available as a reproducible package with the 53 page texts, labels, code and results.

My main takeaway is that more clues do not automatically mean better classification. The SVM was the strongest approach here, while the financial errors showed why looking beyond overall accuracy matters.

## Slide 18 — Sources and assistance | 14:35–15:00

The original documents came from the DOJ Epstein Library. The project repository contains the report and study materials.

I used NLTK and scikit-learn for the classification work. Codex assisted with project design, source-page annotation, coding, experiments, analysis and drafting.

Thank you for listening. I’m happy to take questions.
