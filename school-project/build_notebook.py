"""Build the standalone classifier notebook from the frozen study inputs."""
import argparse
import base64
import hashlib
import json
import textwrap
import tempfile
import zipfile
import zlib
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'submission/Epstein_Files_Classifier.ipynb'


def build():
    paths = ['data/labeled-pages.csv', 'data/corpus-inventory.csv',
             'data/review-queue.csv', 'results/metrics.json', 'results/predictions.csv',
             'results/folds.json', 'results/provenance.json']
    bundle = {name: (ROOT/name).read_bytes().decode('utf-8') for name in paths}
    payload = base64.b64encode(zlib.compress(json.dumps(bundle).encode('utf-8'), 9)).decode()
    cells = []

    def md(source):
        cells.append(nbf.v4.new_markdown_cell(textwrap.dedent(source).strip()))

    def code(source, hidden=False):
        cell = nbf.v4.new_code_cell(textwrap.dedent(source).strip())
        if hidden:
            cell.metadata['jupyter'] = {'source_hidden': True}
            cell.metadata['tags'] = ['embedded-data']
        cells.append(cell)

    md('''
    # The Epstein Files: Classifying Opening Pages with NLP
    **Jorge Guiragossian — Syracuse University IST 664 — December 2026**

    This notebook compares ways to sort an opening page into **correspondence, legal,
    or financial records**. It includes the data, exploratory analysis (EDA), text
    preparation, feature functions, model training, evaluation, and error review.

    **Scope:** The experiment uses **53 opening pages from 53 PDFs**. It does not
    classify every page in the project's 265-PDF collection. Labels came from
    AI-assisted editorial source review and can contain mistakes. They describe
    document type, not whether a document's statements are true.

    **Run this notebook:** Choose a Python 3.12 kernel, then **Restart Kernel and Run All**.
    All study data and code are inside this file. No original PDFs, repo checkout,
    credentials, NLTK corpus download, or internet connection is needed after installing packages.
    Saved outputs let you read the findings without running the code.
    ''')
    md('''
    ## Contents
    1. Set up the environment and load the data
    2. Explore the sample and check its quality
    3. Prepare the text and define useful clues
    4. Create fair training and testing rounds
    5. Train the classifiers and baseline
    6. Compare results and inspect mistakes
    7. Check reproducibility and draw conclusions

    The study's sample, group assignments, and seven model configurations were fixed
    before the original evaluation. The EDA below documents that frozen study; it
    does not change the labels or tune the models using their test scores.
    ''')
    md('''
    ## 1. Set up the environment
    These packages handle tables, plots, word processing, and classification.
    If the import cell fails, uncomment and run the installation line below once,
    restart the kernel, and run all cells again. Installing packages requires internet access.
    The versions match the study's modeling environment.
    ''')
    code('''
    # Optional one-time installation in this notebook's Python environment:
    # %pip install nltk==3.9.2 scikit-learn==1.7.2 numpy==2.5.5 scipy==1.18.1 matplotlib==3.10.7 pandas==3.0.1
    ''')
    code('''
    import base64
    import collections
    import hashlib
    import importlib.metadata
    import io
    import json
    import math
    import platform
    import re
    import statistics
    import zlib

    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from IPython.display import display, Markdown
    from nltk import NaiveBayesClassifier
    from nltk.tokenize import RegexpTokenizer
    from sklearn.metrics import classification_report, confusion_matrix
    from sklearn.model_selection import StratifiedGroupKFold
    from sklearn.svm import LinearSVC

    SEED = 1729
    CLASSES = ['correspondence', 'financial', 'legal']
    COLORS = {'correspondence': '#1c6e70', 'financial': '#c56836', 'legal': '#527b94'}
    TOKENIZER = RegexpTokenizer(r"[A-Za-z]+(?:'[A-Za-z]+)?")
    plt.rcParams.update({'figure.dpi': 120, 'font.size': 10,
                         'axes.spines.top': False, 'axes.spines.right': False})
    pd.set_option('display.max_colwidth', 70)
    pd.set_option('display.max_rows', 30)

    versions = {'Python': platform.python_version()}
    for package in ['nltk', 'scikit-learn', 'numpy', 'scipy', 'matplotlib', 'pandas']:
        versions[package] = importlib.metadata.version(package)
    display(pd.Series(versions, name='Installed version').to_frame())
    ''')
    md('''
    ### Load the self-contained study data
    The next cell contains a compressed copy of the study inputs, including all 53
    page texts and labels. Compression keeps the notebook smaller; it does not
    download or hide any extra code. You can expand the cell to see the data-loading code.

    The larger collection inventory explains how the sample was chosen. Its suggested
    routing categories are **not** the target labels used to train or score the models.
    Recorded results are included only for a final reproduction check, never for training.
    ''')
    code("import base64, json, zlib\nFROZEN_DATA = (\n" +
         '\n'.join('    '+repr(chunk) for chunk in textwrap.wrap(payload, 100)) +
         "\n)\nbundle = json.loads(zlib.decompress(base64.b64decode(FROZEN_DATA)))\n"
         "print('Loaded the embedded study files. No external files were read.')", hidden=True)
    code('''
    df = pd.read_csv(io.StringIO(bundle['data/labeled-pages.csv']), keep_default_na=False)
    inventory = pd.read_csv(io.StringIO(bundle['data/corpus-inventory.csv']), keep_default_na=False)
    review_queue = pd.read_csv(io.StringIO(bundle['data/review-queue.csv']), keep_default_na=False)
    recorded_metrics = json.loads(bundle['results/metrics.json'])
    recorded_folds = json.loads(bundle['results/folds.json'])
    recorded_provenance = json.loads(bundle['results/provenance.json'])

    # A checksum detects accidental changes to the frozen input file.
    csv_bytes = bundle['data/labeled-pages.csv'].encode('utf-8')
    assert hashlib.sha256(csv_bytes).hexdigest() == recorded_provenance['input_sha256']
    assert len(df) == 53 and len(inventory) == 265
    assert set(df['label']) == set(CLASSES)
    assert df['file_id'].is_unique
    assert (df['pdf_page'] == 1).all()
    assert all(hashlib.sha256(r.text.encode('utf-8')).hexdigest() == r.text_sha256
               for r in df.itertuples())

    print(f'{len(df)} labeled opening pages; {df.group_id.nunique()} source/style groups.')
    display(df[['file_id', 'pdf_page', 'label', 'group_id']].head())
    ''')
    md('''
    ### What the labels mean

    | Category | Meaning in this study |
    | --- | --- |
    | Correspondence | Email chains, ordinary letters, or addressed internal agency communications |
    | Legal | Court filings, orders, warrants, transcripts, regulations, or prosecution memoranda |
    | Financial | Bank/portfolio statements, account forms, or bank customer-screening reports |

    The opening page sets the label, even when later pages have other formats.
    Court-directed letters count as legal by purpose. Emails discussing legal matters
    still count as correspondence when their message form is visible. The embedded
    annotation records explain individual decisions and groups.
    ''')
    md('''
    ## 2. Explore the sample and check its quality
    The project had 265 PDFs, but many opening pages had little readable text.
    An initial screen found 150 pages with enough words to consider. The study
    deliberately selected 54 candidates to keep this first experiment manageable.
    One financial page had garbled extracted text and was excluded, leaving 53.
    This is a selected sample, not a random picture of the whole DOJ release.
    ''')
    code('''
    readiness_order = ['text_adequate', 'text_limited', 'image_or_sparse']
    readiness_names = ['Enough text to screen', 'Limited text', 'Sparse or image-heavy']
    readiness = inventory.text_readiness.value_counts().reindex(readiness_order)
    flow = pd.DataFrame({'Stage': ['PDFs in collection', 'Text-adequate opening pages',
                                  'Candidates reviewed', 'Usable labeled pages'],
                         'Count': [len(inventory), int(readiness.iloc[0]), len(review_queue), len(df)]})
    display(flow)
    display(review_queue.loc[review_queue.gold_label.str.startswith('exclude'),
                             ['file_id', 'gold_label', 'rationale']])

    fig, ax = plt.subplots(figsize=(8, 3.2))
    bars = ax.barh(readiness_names, readiness.to_numpy(), color=['#1c6e70', '#527b94', '#b8aaa0'])
    ax.bar_label(bars, padding=4)
    ax.set(xlabel='Opening pages', title='Text availability in the 265-PDF collection', xlim=(0, 175))
    ax.invert_yaxis()
    plt.tight_layout()
    plt.show()
    ''')
    md('''
    The text screen counted alphabetic words: at least 60 for the first group,
    20–59 for limited text, and fewer than 20 for sparse pages. A high word count
    does not guarantee good extraction, which is why the selected pages also received source review.

    ### Category balance
    The sample includes more correspondence than financial pages. Overall accuracy
    can hide weak performance on the smaller category, so evaluation will also give
    each category equal weight.
    ''')
    code('''
    order = ['correspondence', 'legal', 'financial']
    counts = df.label.value_counts().reindex(order)
    distribution = pd.DataFrame({'Pages': counts, 'Share (%)': (100 * counts / len(df)).round(1)})
    display(distribution)

    fig, ax = plt.subplots(figsize=(7, 3.5))
    bars = ax.bar(counts.index, counts.values, color=[COLORS[c] for c in order])
    ax.bar_label(bars, padding=3)
    ax.set(ylabel='Opening pages', ylim=(0, 25), title='The 53-page labeled sample')
    plt.tight_layout()
    plt.show()
    ''')
    md('''
    ### Missing values, duplicates, and source links
    These checks look for blank inputs and repeated IDs or text. Every retained row
    also carries a DOJ source link and a fingerprint of its source PDF and page text.
    Different text fingerprints do not prove that pages are independent: similar
    templates and related records can still overlap.
    ''')
    code('''
    required = ['file_id', 'text', 'label', 'group_id', 'source_url', 'source_pdf_sha256', 'text_sha256']
    quality = pd.DataFrame({
        'Field': required,
        'Blank values': [df[c].astype(str).str.strip().eq('').sum() for c in required]
    })
    display(quality)
    print('Repeated document IDs:', df.file_id.duplicated().sum())
    print('Repeated exact page-text fingerprints:', df.text_sha256.duplicated().sum())
    assert quality['Blank values'].sum() == 0
    assert df.source_url.str.startswith('https://www.justice.gov/').all()
    display(df.groupby('label', sort=True).head(1)[['file_id', 'label', 'source_url']])
    ''')
    md('''
    ### Page length and related records
    Some pages contain much more text than others. That can affect the clues a
    classifier sees. Here, length means alphabetic word tokens, not all printed
    characters or financial numbers.

    Repeated bank statements and related court forms stay in the same source/style
    group. This reduces the chance of learning from one template and testing on a
    very similar copy. Grouping is conservative and cannot remove every hidden similarity.
    ''')
    code('''
    df['raw_word_count'] = df.text.map(lambda t: len(TOKENIZER.tokenize(t)))
    length_summary = df.groupby('label').raw_word_count.agg(['count', 'min', 'median', 'max'])
    length_summary.columns = ['Pages', 'Fewest words', 'Median words', 'Most words']
    display(length_summary)

    bins = np.linspace(0, df.raw_word_count.max() + 1, 13)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3), sharex=True, sharey=True)
    for ax, label in zip(axes, order):
        ax.hist(df.loc[df.label == label, 'raw_word_count'], bins=bins, color=COLORS[label])
        ax.set(title=label.capitalize(), xlabel='Alphabetic words')
    axes[0].set_ylabel('Pages')
    fig.suptitle('Opening-page lengths vary within each category')
    plt.tight_layout()
    plt.show()

    group_summary = df.groupby('label').agg(Pages=('file_id', 'size'), Groups=('group_id', 'nunique'))
    display(group_summary)
    display(df.groupby('group_id').size().sort_values(ascending=False).head(8).rename('Pages').to_frame())
    ''')
    md('''
    **What the EDA tells us:** The categories have unequal counts, and the 53 pages
    represent only 25 groups. Financial records have just four groups, including a
    large family of nine bank statements. This makes a perfectly balanced three-way
    split difficult. The models must face both a new page and, where grouped, a new
    document family. These counts do not describe category prevalence in the full release.
    ''')
    md('''
    ## 3. Prepare the text and define useful clues
    A classifier needs a consistent representation of each page. Both versions
    lowercase words so that “Bank” and “bank” count alike. The cleaned version also
    removes selected document stamps, footers, URL lines, and common words such as
    “the.” These steps aim to reduce noise; the experiments test whether they help.

    The functions below reproduce the original study. They use NLTK's word tokenizer
    with a regular-expression rule, so no downloaded language resources are needed.
    ''')
    code('''
    STOP = set("""a an the and or but if of to in on at for from by with as is are was were be
    been being it its this that these those i you he she we they me my your our their his
    her them us not no do does did have has had will would can could should may must
    shall also any all each more than then there here which who what when where how
    into about""".split())

    def cleaned(text):
        lines = []
        for line in text.splitlines():
            s = line.strip()
            if re.search(r'^(?:EFTA\\S*|(?:SDNY|GM_GLSDNY|GM_GJ_SDNY|DB-SDNY)[_ -]\\S*)', s, re.I):
                continue
            if re.search(r'^(?:https?://|file://|Page\\s+\\d+\\s+(?:of|$)|CONFIDENTIAL\\s*(?:$|[-—]))', s, re.I):
                continue
            lines.append(line)
        return '\\n'.join(lines)

    def words(text, do_clean):
        source = cleaned(text) if do_clean else text
        result = TOKENIZER.tokenize(source.lower())
        return [w for w in result if w not in STOP] if do_clean else result

    # Invented sentence, used only to explain the steps.
    example = 'The Bank sent the Statement.'
    print('Original:', example)
    print('Lowercase word tokens:', words(example, False))
    print('After extra cleaning:', words(example, True))
    ''')
    md('''
    ### Word presence and word pairs
    **Bag of words** records whether each selected word appears on a page.
    **Bigrams** add word pairs, which may capture clues that single words miss.
    In cleaned text, pairs are adjacent *after* common words are removed.

    Only training pages choose the most frequent 500 or 1,000 words and 500 pairs.
    Test pages cannot influence that vocabulary. Matching frequency ties use
    alphabetical order so repeated runs make the same choice.
    ''')
    code('''
    def frequent(items, k):
        counts = collections.Counter(items)
        return [item for item, count in
                sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:k]]

    def bag_of_words_features(tokens, vocabulary):
        present = set(tokens)
        return {f'word:{w}': w in present for w in vocabulary}

    def bigram_features(tokens, vocabulary):
        present = set(zip(tokens, tokens[1:]))
        return {f'bigram:{a} {b}': (a, b) in present for a, b in vocabulary}

    print(bag_of_words_features(['bank', 'statement'], ['bank', 'court', 'statement']))
    print(bigram_features(['bank', 'statement'], [('bank', 'statement'), ('court', 'order')]))
    ''')
    md('''
    ### A custom feature function: text structure
    Word choice is not the only clue. Bank statements often contain numbers and
    currency symbols; emails often contain headings such as “From:”. This custom
    function measures ten patterns in extracted text and turns them into **29 yes/no clues**.

    It also measures word variety using entropy: higher values mean the words are
    spread more evenly across different terms. The cutoffs were fixed before testing,
    rather than chosen to improve test scores. These are text patterns, not measurements
    of the original PDF's visual layout.
    ''')
    code('''
    STRUCTURE_CUTOFFS = {
        'line_count': [10, 25, 50],
        'median_line_length': [20, 50, 90],
        'short_line_fraction': [.25, .5, .75],
        'digit_fraction': [.02, .08, .2],
        'currency_fraction': [.001, .01],
        'uppercase_fraction': [.1, .3, .6],
        'lexical_entropy': [4, 5, 6],
        'header_lines': [1, 3, 5],
        'numbered_lines': [1, 3, 6],
        'token_count': [60, 150, 300],
    }

    def structure_measurements(text):
        lines = [s.strip() for s in cleaned(text).splitlines() if s.strip()]
        chars = ''.join(lines)
        denominator = max(1, len(chars))
        tokens = TOKENIZER.tokenize(chars.lower())
        counts = collections.Counter(tokens)
        entropy = -sum((n / max(1, len(tokens))) * math.log2(n / max(1, len(tokens)))
                       for n in counts.values())
        return {
            'line_count': len(lines),
            'median_line_length': statistics.median(map(len, lines)) if lines else 0,
            'short_line_fraction': sum(len(s) < 25 for s in lines) / max(1, len(lines)),
            'digit_fraction': sum(c.isdigit() for c in chars) / denominator,
            'currency_fraction': sum(c in '$£€' for c in chars) / denominator,
            'uppercase_fraction': sum(c.isupper() for c in chars) / denominator,
            'lexical_entropy': entropy,
            'header_lines': sum(bool(re.match(r'(?i)(from|to|sent|subject|cc|date)\\s*:', s)) for s in lines),
            'numbered_lines': sum(bool(re.match(r'^\\d+[.)]\\s', s)) for s in lines),
            'token_count': len(tokens),
        }

    def structure_features(text):
        measures = structure_measurements(text)
        return {f'structure:{name}>={cutoff}': measures[name] >= cutoff
                for name, cutoffs in STRUCTURE_CUTOFFS.items() for cutoff in cutoffs}

    assert len(structure_features(example)) == 29
    display(pd.DataFrame({'Measurement': list(STRUCTURE_CUTOFFS),
                          'Fixed cutoffs': list(STRUCTURE_CUTOFFS.values())}))
    ''')
    md('''
    ### Combine the clues and declare the experiments
    Six Naive Bayes versions test different clues. One linear support vector machine
    (SVM) uses the same combined clues as the full Naive Bayes version. This provides
    a comparison between algorithms with the input clues held constant.

    Document IDs, source URLs stored as metadata, group names, and target labels
    never enter the feature function. Names and repeated wording can remain in page
    text and may still act as shortcuts. Cleaning is not perfect.
    ''')
    code('''
    CONFIGS = {
        'nb_raw_unigrams_1000': dict(clean=False, k=1000, bigrams=0, structure=False, algorithm='nb'),
        'nb_clean_unigrams_500': dict(clean=True, k=500, bigrams=0, structure=False, algorithm='nb'),
        'nb_clean_unigrams_1000': dict(clean=True, k=1000, bigrams=0, structure=False, algorithm='nb'),
        'nb_clean_bigrams': dict(clean=True, k=1000, bigrams=500, structure=False, algorithm='nb'),
        'nb_clean_structure': dict(clean=True, k=1000, bigrams=0, structure=True, algorithm='nb'),
        'nb_combined': dict(clean=True, k=1000, bigrams=500, structure=True, algorithm='nb'),
        'svm_combined': dict(clean=True, k=1000, bigrams=500, structure=True, algorithm='svm'),
    }
    MODEL_NAMES = {
        'majority_baseline': 'Training majority',
        'nb_raw_unigrams_1000': 'NB raw 1000 words',
        'nb_clean_unigrams_500': 'NB clean 500 words',
        'nb_clean_unigrams_1000': 'NB clean 1000 words',
        'nb_clean_bigrams': 'NB words + word pairs',
        'nb_clean_structure': 'NB words + text patterns',
        'nb_combined': 'NB combined',
        'svm_combined': 'SVM combined',
    }

    def fit_space(training_texts, config):
        tokenized = [words(t, config['clean']) for t in training_texts]
        return {
            'unigrams': frequent((w for doc in tokenized for w in doc), config['k']),
            'bigrams': frequent(((a, b) for doc in tokenized for a, b in zip(doc, doc[1:])), config['bigrams']),
            'config': config,
        }

    def combined_features(text, space):
        config = space['config']
        tokens = words(text, config['clean'])
        features = bag_of_words_features(tokens, space['unigrams'])
        features.update(bigram_features(tokens, space['bigrams']))
        if config['structure']:
            features.update(structure_features(text))
        return features

    display(pd.DataFrame(CONFIGS).T.rename(columns={
        'clean': 'Extra cleaning', 'k': 'Word vocabulary', 'bigrams': 'Word-pair vocabulary',
        'structure': 'Text patterns', 'algorithm': 'Algorithm'}))
    ''')
    md('''
    ## 4. Create fair training and testing rounds
    Three-fold cross-validation gives every page one turn in the test set.
    Closely related pages stay in the same group. Every model uses identical rounds.
    The vocabulary is then learned separately inside each training round.

    The groups have different sizes, so the rounds are unequal. That is a tradeoff:
    avoiding similar pages in training and testing matters more than forcing equal counts.
    ''')
    code('''
    texts = df.text.tolist()
    labels = df.label.tolist()
    groups = df.group_id.tolist()
    ids = df.file_id.tolist()
    splitter = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    splits = list(splitter.split(texts, labels, groups))
    fold_rows = []
    held_out = []

    for fold, (train, test) in enumerate(splits, 1):
        train_groups = {groups[i] for i in train}
        test_groups = {groups[i] for i in test}
        assert train_groups.isdisjoint(test_groups)
        assert {labels[i] for i in train} == set(CLASSES)
        assert {labels[i] for i in test} == set(CLASSES)
        assert [ids[i] for i in train] == recorded_folds[fold-1]['train_ids']
        assert [ids[i] for i in test] == recorded_folds[fold-1]['test_ids']
        held_out.extend(test.tolist())
        row = {'Round': fold, 'Training pages': len(train), 'Test pages': len(test),
               'Shared groups': len(train_groups & test_groups)}
        row.update({f'Test {c}': sum(labels[i] == c for i in test) for c in CLASSES})
        fold_rows.append(row)

    assert sorted(held_out) == list(range(len(df)))
    fold_table = pd.DataFrame(fold_rows)
    display(fold_table)

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.barh(fold_table.Round, fold_table['Training pages'], color='#1c6e70', label='Training')
    ax.barh(fold_table.Round, fold_table['Test pages'], left=fold_table['Training pages'],
            color='#c56836', label='Testing')
    for row in fold_rows:
        y = row['Round']
        ax.text(row['Training pages']/2, y, str(row['Training pages']), ha='center', va='center', color='white')
        ax.text(row['Training pages']+row['Test pages']/2, y, str(row['Test pages']), ha='center', va='center', color='white')
    ax.set(yticks=[1, 2, 3], yticklabels=['Round 1', 'Round 2', 'Round 3'], xlabel='Pages',
           title='Each round contains all 53 pages, with different roles', xlim=(0, 53))
    ax.invert_yaxis()
    ax.legend(loc='upper center', bbox_to_anchor=(.5, -.25), ncol=2)
    plt.tight_layout()
    plt.show()
    ''')
    md('''
    ### Inspect a training vocabulary without using test pages
    This word-frequency chart uses only Round 1's training text. It is descriptive;
    the model configurations stay unchanged. Words that are common in this selected
    sample may reflect its document templates rather than general document types.
    ''')
    code('''
    first_train, first_test = splits[0]
    training_counts = collections.Counter(w for i in first_train for w in words(texts[i], True))
    top = training_counts.most_common(15)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh([w for w, n in top][::-1], [n for w, n in top][::-1], color='#527b94')
    ax.set(xlabel='Occurrences in training pages', title='Common cleaned words in Round 1 training text')
    plt.tight_layout()
    plt.show()

    # A test-only word must not enter a vocabulary fitted on training text.
    probe = fit_space(['bank statement balance', 'court order hearing'], CONFIGS['nb_combined'])
    before = json.dumps(probe, sort_keys=True)
    test_features = combined_features('unseenholdoutsentinel from sender', probe)
    assert 'unseenholdoutsentinel' not in probe['unigrams']
    assert not any('unseenholdoutsentinel' in key for key in test_features)
    assert before == json.dumps(probe, sort_keys=True)
    print('PASS: test-only words do not change the training vocabulary.')
    ''')
    md('''
    ## 5. Train the classifiers and baseline
    Naive Bayes learns how strongly each clue is associated with a category.
    The linear SVM learns boundaries between categories from the same yes/no clues.
    The SVM matrix below is built explicitly from the feature dictionary: no built-in
    text vectorizer is used.

    A simple **baseline** always predicts the most common category in the training
    pages. It helps show what happens without learning useful text clues.

    **Scoring:** Accuracy is the share of correct predictions. Precision asks how
    often a category prediction is right. Recall asks how many pages in that category
    are found. F1 balances precision and recall. **Macro-F1** averages F1 across the
    three categories so they count equally. Undefined scores are set to zero.
    ''')
    code('''
    def score(actual, predicted):
        report = classification_report(actual, predicted, labels=CLASSES,
                                       output_dict=True, zero_division=0)
        return {
            'accuracy': sum(a == b for a, b in zip(actual, predicted)) / len(actual),
            'macro_f1': report['macro avg']['f1-score'],
            'weighted_f1': report['weighted avg']['f1-score'],
            'per_class': {c: report[c] for c in CLASSES},
            'confusion_matrix': confusion_matrix(actual, predicted, labels=CLASSES).tolist(),
        }

    results, prediction_rows, spaces = {}, [], {}
    for name, config in [('majority_baseline', None), *CONFIGS.items()]:
        oof = [None] * len(df)   # One held-out prediction for each page.
        fold_scores, feature_counts = [], []
        for fold, (train, test) in enumerate(splits, 1):
            if config is None:
                counts = collections.Counter(labels[i] for i in train)
                majority = sorted(CLASSES, key=lambda c: (-counts[c], c))[0]
                predicted = [majority] * len(test)
                feature_counts.append(0)
            else:
                # Fit vocabulary here, using this round's training pages only.
                space = fit_space([texts[i] for i in train], config)
                spaces[(name, fold)] = space
                train_features = [combined_features(texts[i], space) for i in train]
                test_features = [combined_features(texts[i], space) for i in test]
                keys = sorted(train_features[0])
                feature_counts.append(len(keys))
                if config['algorithm'] == 'nb':
                    model = NaiveBayesClassifier.train(list(zip(train_features, [labels[i] for i in train])))
                    predicted = model.classify_many(test_features)
                else:
                    X_train = np.array([[int(row[key]) for key in keys] for row in train_features], dtype=float)
                    X_test = np.array([[int(row[key]) for key in keys] for row in test_features], dtype=float)
                    model = LinearSVC(C=1.0, random_state=SEED, max_iter=20000)
                    model.fit(X_train, [labels[i] for i in train])
                    predicted = model.predict(X_test).tolist()
            fold_scores.append(score([labels[i] for i in test], predicted))
            for i, prediction in zip(test, predicted):
                assert oof[i] is None
                oof[i] = prediction
                prediction_rows.append({'model': name, 'fold': fold, 'file_id': ids[i],
                                        'group_id': groups[i], 'actual': labels[i], 'predicted': prediction})
        assert all(value is not None for value in oof)
        results[name] = score(labels, oof)
        results[name].update({
            'folds': fold_scores, 'feature_counts': feature_counts,
            'fold_macro_f1_mean': float(np.mean([r['macro_f1'] for r in fold_scores])),
            'fold_macro_f1_std': float(np.std([r['macro_f1'] for r in fold_scores], ddof=1)),
        })
        print(f"{MODEL_NAMES[name]}: macro-F1={results[name]['macro_f1']:.3f}, accuracy={results[name]['accuracy']:.3f}")

    predictions = pd.DataFrame(prediction_rows)
    ''')
    md('''
    ## 6. Compare results and inspect mistakes
    These scores combine the 53 held-out predictions for each version. They do not
    include predictions made on the same pages used to train that model.

    The “round mean” and “round SD” summarize the three separate scores. SD measures
    their spread, not a confidence interval. The rounds have different sizes, so
    their mean differs from the main pooled score.
    ''')
    code('''
    comparison = pd.DataFrame([
        {'Model': MODEL_NAMES[name], 'Accuracy': result['accuracy'],
         'Macro-F1': result['macro_f1'], 'Weighted F1': result['weighted_f1'],
         'Round F1 mean': result['fold_macro_f1_mean'], 'Round F1 SD': result['fold_macro_f1_std']}
        for name, result in results.items()
    ]).set_index('Model')
    display(comparison.round(3))

    ranked = comparison.sort_values('Macro-F1')
    fig, ax = plt.subplots(figsize=(9, 4.5))
    colors = ['#c56836' if name == 'SVM combined' else '#9a9a94' if name == 'Training majority'
              else '#1c6e70' for name in ranked.index]
    bars = ax.barh(ranked.index, ranked['Macro-F1'], color=colors)
    ax.bar_label(bars, fmt='%.3f', padding=4)
    ax.set(xlabel='Macro-F1 (each category counts equally)', xlim=(0, 1),
           title='All versions use the same grouped testing rounds')
    plt.tight_layout()
    plt.show()
    ''')
    md('''
    **Main finding:** The combined SVM scored highest (macro-F1 **0.796**).
    The strongest Naive Bayes version used **500 cleaned words** (0.560).
    A larger vocabulary, word pairs, or combining all clues did not automatically
    improve Naive Bayes. Text-pattern clues helped the cleaned 1,000-word model,
    but the simpler 500-word version still performed better.

    The baseline's very low score needs context. The most common training category
    was often uncommon in the corresponding test set. This reflects uneven source
    groups; its low score alone does not prove that the learned models generalize well.
    ''')
    code('''
    baseline_rows = []
    for fold, (train, test) in enumerate(splits, 1):
        counts = collections.Counter(labels[i] for i in train)
        chosen = sorted(CLASSES, key=lambda c: (-counts[c], c))[0]
        baseline_rows.append({'Round': fold, 'Training-majority category': chosen,
                              'That category in training': counts[chosen],
                              'That category in test': sum(labels[i] == chosen for i in test),
                              'Total test pages': len(test)})
    display(pd.DataFrame(baseline_rows))

    combined = predictions[predictions.model.isin(['nb_combined', 'svm_combined'])].copy()
    correct = combined.assign(correct=combined.actual.eq(combined.predicted)).groupby('model').correct.sum()
    display(correct.rename(index=MODEL_NAMES).rename('Correct pages out of 53').to_frame())
    ''')
    md('''
    With identical combined clues, the SVM correctly classified **43 pages**, compared
    with **29** for Naive Bayes. That is 14 more correct pages in this sample. This
    comparison holds the clues constant but does not establish statistical significance.
    Only one SVM configuration was tested, so it cannot show which clue type helped SVM most.

    ### Look at each category
    The next table shows precision, recall, and F1 for **every model**. Support means
    the number of actual pages in the category. The chart then focuses on the combined
    SVM to show where its overall 81% accuracy hides weaker performance.
    ''')
    code('''
    class_rows = []
    for name, result in results.items():
        for category, metrics in result['per_class'].items():
            class_rows.append({'Model': MODEL_NAMES[name], 'Category': category,
                               'Precision': metrics['precision'], 'Recall': metrics['recall'],
                               'F1': metrics['f1-score'], 'Support': int(metrics['support'])})
    class_metrics = pd.DataFrame(class_rows)
    display(class_metrics.round(3))

    svm = predictions[predictions.model == 'svm_combined'].copy()
    svm_classes = class_metrics[class_metrics.Model == 'SVM combined'].set_index('Category').reindex(order)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    bars = ax.bar(order, svm_classes.Recall, color=[COLORS[c] for c in order])
    ax.bar_label(bars, labels=['20 / 21', '15 / 18', '8 / 14'], padding=4)
    ax.set(ylim=(0, 1.12), ylabel='Share correctly identified',
           title='SVM finds fewer of the financial pages')
    from matplotlib.ticker import PercentFormatter
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    plt.tight_layout()
    plt.show()
    ''')
    md('''
    The SVM found **20 of 21 correspondence pages**, **15 of 18 legal pages**, and
    **8 of 14 financial pages**. Financial precision is 1.000: every page it predicted
    as financial was financial. But it missed six actual financial pages, so financial
    recall is much lower (0.571). Precision and recall answer different questions.

    ### Where did the SVM make mistakes?
    In this confusion matrix, rows show the editorial target category and columns
    show the prediction. The diagonal contains correct predictions. The error table
    links every mistake to its source PDF without repeating sensitive document contents.
    ''')
    code('''
    cm = np.array(results['svm_combined']['confusion_matrix'])
    display(pd.DataFrame(cm, index=pd.Index(CLASSES, name='Actual'),
                         columns=pd.Index(CLASSES, name='Predicted')))
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.imshow(cm, cmap='Blues')
    ax.set(xticks=range(3), yticks=range(3), xticklabels=CLASSES, yticklabels=CLASSES,
           xlabel='Predicted category', ylabel='Editorial target', title='Combined SVM: all held-out predictions')
    for row in range(3):
        for column in range(3):
            ax.text(column, row, str(cm[row, column]), ha='center', va='center',
                    color='white' if cm[row, column] > 10 else '#102c3b')
    plt.tight_layout()
    plt.show()

    errors = svm[svm.actual != svm.predicted].merge(
        df[['file_id', 'source_url', 'rationale']], on='file_id', validate='one_to_one')
    display(errors[['file_id', 'fold', 'actual', 'predicted', 'source_url', 'rationale']])
    assert len(errors) == 10
    ''')
    md('''
    **What the mistakes suggest:** Three bank **Know Your Customer** screening forms
    were predicted as legal, and three statements as correspondence. Legal/compliance
    wording and address blocks can overlap across these types. Court-directed letters
    and a prosecution memo can also look like correspondence. An internal agency
    communication looked more legal than a typical email.

    These are possible explanations from reviewing the source forms, not proof of
    what caused each prediction. The labels and rounds stayed unchanged after error review.
    ''')
    md('''
    ## 7. Check reproducibility and draw conclusions
    This cell checks the notebook's newly calculated scores, predictions, and feature
    counts against the original study. The stored results are used only here, after
    training. It also confirms that each model produced exactly one test prediction
    per page. Different package versions can change results, so the environment is
    recorded at the start.
    ''')
    code('''
    recorded_predictions = pd.read_csv(io.StringIO(bundle['results/predictions.csv']))
    sort_by = ['model', 'file_id']
    pd.testing.assert_frame_equal(
        predictions.sort_values(sort_by).reset_index(drop=True),
        recorded_predictions.sort_values(sort_by).reset_index(drop=True),
        check_dtype=False,
    )
    assert CONFIGS == recorded_provenance['configs']
    for name, result in results.items():
        for metric in ['accuracy', 'macro_f1', 'weighted_f1', 'fold_macro_f1_mean', 'fold_macro_f1_std']:
            assert np.isclose(result[metric], recorded_metrics[name][metric], rtol=0, atol=1e-12)
        assert result['confusion_matrix'] == recorded_metrics[name]['confusion_matrix']
        assert result['feature_counts'] == recorded_metrics[name]['feature_counts']
        model_predictions = predictions[predictions.model == name]
        assert len(model_predictions) == len(df)
        assert model_predictions.file_id.is_unique

    print('PASS: all seven classifier versions and the baseline reproduce the recorded predictions and scores.')
    print('PASS: group separation, complete test coverage, text fingerprints, and training-only vocabulary checks.')
    ''')
    md('''
    ### Conclusions and next steps
    The combined SVM performed best in this first test, with **43 of 53 opening pages
    correct (81%)** and macro-F1 **0.796**. Naive Bayes worked best with a smaller,
    cleaned vocabulary. Adding more clues did not guarantee improvement.

    The sample is small, deliberately selected, and based on AI-assisted labels.
    Similar document families dominate parts of it, especially financial records.
    The strongest version was chosen using these same cross-validation results;
    there is **no separate final test set** and no claim of statistical significance.
    The results do not establish performance on the entire Epstein Files release.

    Next steps are to collect more varied pages, have people check the labels,
    clarify ambiguous category boundaries, and test the chosen approach on new
    documents. SVM versions with different clue combinations should also be compared
    in a future, preplanned study. No classifier from this notebook is deployed in the viewer.

    **Sources:** [DOJ Epstein Library](https://www.justice.gov/epstein),
    [study code and data](https://github.com/jorgeguiragossian/Epstein_Files/tree/main/school-project),
    [NLTK Naive Bayes](https://www.nltk.org/api/nltk.classify.naivebayes.html),
    [grouped cross-validation](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html),
    and [linear SVM](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html).

    **Assistance disclosure:** Codex assisted with study design, AI-assisted editorial
    labels, code, execution, analysis, and notebook drafting.
    ''')
    notebook = nbf.v4.new_notebook(cells=cells, metadata={
        'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
        'language_info': {'name': 'python', 'version': '3.12.14'},
        'study': {'scope': '53 opening pages; classification only',
                  'embedded_csv_sha256': hashlib.sha256((ROOT/'data/labeled-pages.csv').read_bytes()).hexdigest()}
    })
    nbf.validate(notebook)
    return notebook


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute', action='store_true')
    parser.add_argument('--update-zip', action='store_true')
    args = parser.parse_args()
    notebook = build()
    if args.execute:
        from nbclient import NotebookClient
        client = NotebookClient(notebook, timeout=180, kernel_name='python3',
                                resources={'metadata': {'path': str(ROOT/'submission')}})
        client.execute()
    nbf.validate(notebook)
    TARGET.parent.mkdir(exist_ok=True)
    nbf.write(notebook, TARGET)
    code_cells = [cell for cell in notebook.cells if cell.cell_type == 'code']
    assert not any(output.output_type == 'error' for c in code_cells for output in c.outputs)
    print(f'Saved {TARGET}: {len(notebook.cells)} cells, {len(code_cells)} code cells; executed={args.execute}')
    if args.update_zip:
        archive = ROOT/'submission/Epstein_NLP_Final_Project.zip'
        additions = ['README.md', 'build_report.py', 'build_notebook.py',
                     'requirements-notebook.txt', 'submission/Epstein_Files_Classifier.ipynb']
        replacements = {'Epstein_NLP_Final_Project/'+name: ROOT/name for name in additions}
        with tempfile.TemporaryDirectory(dir=ROOT.parent/'tmp') as temp:
            candidate = Path(temp)/'submission.zip'
            with zipfile.ZipFile(archive) as old, zipfile.ZipFile(candidate, 'w', zipfile.ZIP_DEFLATED) as new:
                for info in old.infolist():
                    if info.filename not in replacements:
                        new.writestr(info, old.read(info.filename))
                for name, path in replacements.items():
                    new.write(path, name)
            with zipfile.ZipFile(candidate) as check:
                assert check.testzip() is None
                assert check.read('Epstein_NLP_Final_Project/submission/'+TARGET.name) == TARGET.read_bytes()
            candidate.replace(archive)
        print('Updated submission ZIP with the standalone executed notebook.')


if __name__ == '__main__':
    main()
