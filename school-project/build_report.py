"""Create a report and submission archive from measured experiment artifacts."""
import collections, csv, hashlib, html, io, json, re, zipfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

ROOT=Path(__file__).resolve().parent
LABELS={'majority_baseline':'Training majority','nb_raw_unigrams_1000':'NB raw 1000 words',
 'nb_clean_unigrams_500':'NB clean 500 words','nb_clean_unigrams_1000':'NB clean 1000 words',
 'nb_clean_bigrams':'NB words + bigrams','nb_clean_structure':'NB words + structure',
 'nb_combined':'NB combined','svm_combined':'SVM combined'}

def main():
    results=json.loads((ROOT/'results/metrics.json').read_text());provenance=json.loads((ROOT/'results/provenance.json').read_text())
    folds=json.loads((ROOT/'results/folds.json').read_text())
    plots=ROOT/'figures';plots.mkdir(exist_ok=True)
    names=list(results)
    fig,ax=plt.subplots(figsize=(9,4.5));ax.barh([LABELS[n] for n in names],[results[n]['macro_f1'] for n in names],color=['#9ca3af']+['#256886']*6+['#c16c34'])
    ax.set(xlim=(0,1),xlabel='Pooled out-of-fold macro-F1',title='Opening-page genre classification: same grouped folds')
    ax.invert_yaxis();ax.spines[['top','right']].set_visible(False)
    for i,n in enumerate(names):ax.text(results[n]['macro_f1']+.012,i,f"{results[n]['macro_f1']:.3f}",va='center')
    fig.tight_layout();fig.savefig(plots/'model-comparison.png',dpi=180);plt.close(fig)
    cm=results['svm_combined']['confusion_matrix'];classes=provenance['classes']
    fig,ax=plt.subplots(figsize=(6,4));ax.imshow(cm,cmap='Blues');ax.set(xticks=range(3),yticks=range(3),xticklabels=classes,yticklabels=classes,xlabel='Predicted',ylabel='Editorial target',title='SVM combined: out-of-fold confusion matrix')
    for i in range(3):
        for j in range(3):ax.text(j,i,str(cm[i][j]),ha='center',va='center',color='white' if cm[i][j]>10 else '#111')
    fig.tight_layout();fig.savefig(plots/'svm-confusion.png',dpi=180);plt.close(fig)
    table=[['Experiment','Accuracy','Macro-F1','Weighted F1','Fold F1 mean / SD']]
    for n,r in results.items():table.append([LABELS[n],f"{r['accuracy']:.3f}",f"{r['macro_f1']:.3f}",f"{r['weighted_f1']:.3f}",f"{r['fold_macro_f1_mean']:.3f} / {r['fold_macro_f1_std']:.3f}"])
    class_table=[['Class','Precision','Recall','F1','Support']]
    for c in classes:
        r=results['svm_combined']['per_class'][c]
        class_table.append([c,*[f"{r[k]:.3f}" for k in ['precision','recall','f1-score']],str(int(r['support']))])
    fold_table=[['Fold','Training C / F / L','Testing C / F / L','SVM macro-F1']]
    for i,f in enumerate(folds):fold_table.append([str(i+1), ' / '.join(str(f['train_counts'].get(c,0)) for c in classes),' / '.join(str(f['test_counts'].get(c,0)) for c in classes),f"{results['svm_combined']['folds'][i]['macro_f1']:.3f}"])
    md=[];story=[];styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='BodyStudy',parent=styles['BodyText'],fontName='Helvetica',fontSize=9.5,leading=13,spaceAfter=8))
    styles['Title'].textColor=colors.HexColor('#16455c');styles['Heading1'].textColor=colors.HexColor('#16455c')
    def para(text):
        md.append(text+'\n');story.append(Paragraph(html.escape(text),styles['BodyStudy']))
    def heading(text):
        md.append('## '+text+'\n');story.append(Paragraph(html.escape(text),styles['Heading1']))
    def tab(rows,widths=None):
        md.append('| '+' | '.join(rows[0])+' |\n| '+' | '.join('---' for _ in rows[0])+' |\n'+'\n'.join('| '+' | '.join(r)+' |' for r in rows[1:])+'\n')
        t=Table([[Paragraph(html.escape(v),styles['BodyStudy']) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e6eef2')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#78909c')),('BOTTOMPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5)]));story.extend([t,Spacer(1,10)])
    def picture(name,width,height):
        md.append(f'![{name}](../figures/{name})\n');story.append(Image(str(plots/name),width=width,height=height))
    def newpage():story.append(PageBreak())
    md.append('# Classifying Opening-Page Genres in the Epstein Files\n')
    story.append(Paragraph('Classifying Opening-Page Genres<br/>in the Epstein Files',styles['Title']))
    para('Jorge Guiragossian | NLP Final Project | Syracuse University IST 664 | December 2026')
    heading('Abstract')
    para('This study tested whether computer programs could sort pages from the publicly available DOJ Epstein Files into three categories: correspondence, such as emails and letters; legal records, such as court orders and warrants; and financial records, such as bank statements and account reports. The project had collected 265 PDF files, but this first experiment used a smaller, deliberately selected sample of readable opening pages representing these categories. It did not label or test all 265 files. Of 54 opening pages selected for review, one was excluded because its extracted text was too garbled. The remaining 53 pages were assigned AI-assisted labels: 21 correspondence, 18 legal and 14 financial. These labels describe only the opening page of each PDF and have not yet been independently checked by a human reviewer. The aim was to compare classification approaches and see whether giving a program more information improved its ability to choose the correct category. Seven versions of two types of classification program were compared with a simple rule that always chose the most common category in the training examples. Testing took place in three rounds, with different pages used for training and testing in each round. Every page was tested once on a program that had not learned from it, and closely related records were kept together to make the comparison fairer. The best-performing program, a linear support vector machine (SVM), correctly classified 43 of the 53 pages, or about 81%. Adding more information did not always improve the other programs. The small, deliberately selected sample and AI-assisted labels mean that further testing is needed before applying the approach to the full collection.')
    heading('1. Research question and project context')
    para('Can hand-engineered lexical and structural features distinguish three opening-page genres, and does combining features improve upon bag-of-words Naive Bayes? A second question compares Naive Bayes with a linear margin classifier on the same combined features. Genre routing could help users browse the existing Epstein Files viewer, but no predictions from this study are deployed there.')
    para('The professor approved using the Epstein Files in place of the datasets named in the assignment. The submission addresses text classification, preprocessing, several feature experiments, a combined feature function, a custom structural feature function, cross-validation, precision/recall/F1, and an advanced classifier comparison. Code and annotations accompany the report. The structural profile is proposed as the new feature function beyond the reported regex/NLTK lab work; the student should confirm its distinction from specific lab examples.')
    heading('2. Corpus, sampling and annotation')
    para('The frozen viewer snapshot contains 265 PDFs and 3,434 PDF pages. Screening the opening page found 150 with at least 60 alphabetic tokens, 32 with 20-59, and 83 with fewer than 20. These are text-availability thresholds, not an OCR quality guarantee. The full DOJ release and all documents in its 12 datasets are outside this experiment. The existing pilot was assembled incrementally and is not a probability sample.')
    para('Sampling was purposive: use text-adequate legal/financial candidates and a varied selection of correspondence. Of 20 routed legal candidates, an exhibit index and an intake report were omitted as outside the chosen genre boundary. All 15 financial candidates were screened; one account application (EFTA00083989) was excluded because its native extraction was dominated by garbled text. Twenty-one correspondence examples were selected across available source batches. The retained 53 pages comprise 21 correspondence, 18 legal and 14 financial examples, with 25 manually recorded source/style-family groups. Selection favors readable, identifiable genres and cannot establish collection-wide class prevalence.')
    newpage()
    heading('3. Label definitions and evidence')
    tab([['Class','Opening-page definition','Examples'],['correspondence','Email chain, ordinary letter, or addressed internal agency communication','EFTA00005707; EFTA02212946'],['legal','Court filing/order/warrant, transcript, regulation, or prosecution memorandum','EFTA01262895; EFTA00027884'],['financial','Bank/portfolio statement, account form, or bank KYC due-diligence report','EFTA01280951; EFTA01294998']],[95,280,129])
    para('One example is PDF page 1 only, even when the PDF is a long or mixed packet. The labeling guide uses function for court-directed submissions: an ECF letter to a judge and an indictment-approval memorandum are legal. An email about litigation remains correspondence when its routing/message form is visible. This mixed form/function boundary is an intentional but imperfect annotation choice. Labels describe genre, not the truth of a document, wrongdoing, identities, or legal outcomes.')
    para('Codex performed the source-image and extracted-text review and recorded editorial target labels and rationales. This is AI-assisted, single-editor annotation; no independent human verification or inter-annotator agreement is claimed. Suggested routing labels were visible during review, so anchoring bias is possible. The student has not yet independently spot-checked the labels. Each retained row includes the DOJ PDF URL, PDF SHA-256, text SHA-256, page number, group and annotation rationale. The source render was consulted for genre, while only extracted text enters the classifier. Hidden text or redactions were not reconstructed.')
    heading('4. Preprocessing and feature functions')
    para('RegexpTokenizer extracts alphabetic English tokens with optional internal apostrophes; tokens are lowercased. Raw features retain stopwords and production-footer tokens. Cleaned features remove EFTA/selected production prefix lines, standalone confidentiality/page-footer lines and URL-starting lines, then remove a fixed local English stoplist. Cleaning is deliberately conservative and incomplete; no stemming, lemmatization, pretrained embeddings or downloaded NLTK corpora are used. Numbers are absent from lexical tokens but remain available to structural measurements.')
    para('bag_of_words_features returns explicit Boolean presence/absence for the most frequent training tokens. Vocabulary sizes of 500 and 1,000 are compared. bigram_features adds the 500 most frequent adjacent token pairs; in cleaned runs these pairs are adjacent after stopword removal and are not necessarily adjacent in the source. Frequency ties are resolved lexically. Vocabulary selection occurs inside each training fold only.')
    para('The custom structure_features function computes ten measurements: nonempty line count, median line length, short-line fraction, digit fraction, currency-symbol fraction, uppercase fraction, lexical entropy, email-header line count, numbered-line count and token count. Fixed threshold comparisons produce 29 Boolean features. Examples include digit fraction >= 0.08, header lines >= 3, and lexical entropy >= 5. The complete fixed thresholds are in features.py. No threshold is learned from held-out pages. This profile captures layout/text-distribution cues rather than adding a list of class names.')
    para('combined_features merges selected unigram, bigram and structural dictionaries. Source IDs, dataset numbers, URLs stored as metadata, reviewed dates and group names are never passed as model metadata features. Raw text can still contain names and residual boilerplate, which may act as source/topic proxies. No built-in sklearn text vectorizer is used.')
    newpage()
    heading('5. Experiments and evaluation protocol')
    para('Configurations were specified before obtaining scores: raw 1,000-word Naive Bayes; cleaned 500-word and 1,000-word Naive Bayes; cleaned 1,000 words plus 500 bigrams; cleaned words plus structure; the full combined Naive Bayes model; and a combined-feature linear SVM. NLTK NaiveBayesClassifier uses its default ELE smoothing. The SVM uses LinearSVC(C=1.0, max_iter=20000, random_state=1729) and a manually constructed matrix whose columns are sorted feature-dictionary keys. Explicit False values represent absence for both learners.')
    para('StratifiedGroupKFold uses three folds, shuffle=True and seed 1729. All configurations reuse exactly those splits. Memberships are saved before fitting. Related indictments, court forms, statements, KYC forms and conservative email families stay together. Four high-overlap opening-page pairs flagged in the audit lie within the recorded groups. One example per PDF prevents page-level leakage; training-only vocabularies prevent test vocabulary leakage. Grouping reduces obvious dependence but cannot guarantee all shared source boilerplate is isolated.')
    para('There are only four financial groups, including a nine-page statement family. The grouping constraint yields markedly uneven folds despite attempted stratification. The split was retained after seeing results, rather than trying seeds to improve scores. Every training and testing fold contains all three classes. C / F / L below means correspondence / financial / legal.')
    tab(fold_table,[45,165,165,129])
    para('Each page is predicted once out of fold. The main metric is macro-F1 computed from all 53 held-out predictions pooled together; it weights the three classes equally. Accuracy and support-weighted F1 are also reported. Precision = TP/(TP+FP), recall = TP/(TP+FN), and F1 = 2PR/(P+R), with zero for undefined values. Fold mean/SD uses the three fold macro-F1 values with sample SD (ddof=1); it is not a confidence interval and differs from pooled macro-F1. No significance claim, nested tuning or independent final test-set claim is made.')
    para('The majority baseline selects the most frequent training label in each fold, with lexical tie-breaking. It performs unusually poorly because training and testing class proportions shift sharply across grouped folds. Its 0.132 accuracy should not be mistaken for the 21/53 whole-sample majority prevalence, or used alone to argue that the learned models generalize well.')
    newpage()
    heading('6. Results')
    tab(table,[155,65,65,78,141])
    picture('model-comparison.png',504,252)
    newpage()
    heading('6. Results (continued)')
    para('The best Naive Bayes configuration was the cleaned 500-word model (macro-F1 0.560). At 1,000 words, cleaning reduced macro-F1 from 0.508 to 0.452; therefore cleaning did not universally help. Reducing the cleaned vocabulary to 500 improved performance. Adding bigrams to 1,000 cleaned words reduced macro-F1 to 0.351. Adding structure instead improved that 1,000-word baseline to 0.508, while the full combined NB model achieved 0.441. These are observed differences on this sample, not controlled evidence that any feature family is generally beneficial or harmful.')
    para('One plausible explanation is that sparse extra vocabulary and correlated bigrams add unstable evidence for Naive Bayes, whose conditional-independence assumption is imperfect. The combined SVM achieved 0.796 macro-F1 and 0.811 accuracy versus 0.441 and 0.547 for combined NB on the same feature dictionaries. This supports further investigation of the linear classifier for this bounded task; a larger independent evaluation is needed before choosing a production model. The SVM comparison does not isolate the benefit of structural features within SVM because no SVM ablation was run.')
    tab(class_table,[140,91,91,91,91])
    para('The per-class SVM table shows why accuracy alone is insufficient: financial recall is weaker than correspondence recall. Financial mistakes concentrate in held-out KYC sheets and some bank statements, rather than being spread evenly across genres. Pooled page metrics give large template families more weight than singleton genres; folds are not independent replicates.')
    newpage()
    heading('7. Error analysis')
    picture('svm-confusion.png',330,220)
    para('Rows are editorial targets and columns predictions, ordered correspondence, financial, legal. The SVM made ten errors: one correspondence page predicted legal, six financial pages misclassified (three as legal and three as correspondence), and three legal pages predicted correspondence. The CSV records all out-of-fold predictions for every configuration, including correct cases.')
    tab([['Page-1 source','Target -> SVM prediction','Interpretation'],['EFTA01294998 / EFTA01296188 / EFTA01297550','financial -> legal','All held-out bank KYC sheets; legal/compliance language and numbered instructions overlap with legal prose.'],['EFTA00005707','correspondence -> legal','Addressed agency communication has investigative prose rather than typical email styling.'],['EFTA00039826','legal -> correspondence','Court-directed ECF letter looks like correspondence; exposes the function/form boundary.'],['EFTA02857524','legal -> correspondence','Prosecution memorandum has To/From routing; also tests the chosen genre boundary.'],['EFTA00009329','legal -> correspondence','A transcript continuation lacks the typical court-title opening.'],['EFTA01285058 / EFTA01285834 / EFTA01288154','financial -> correspondence','Statement openings contain names/address blocks; their statement family is wholly held out.']],[135,125,244])
    para('These explanations are qualitative observations from the source forms, not causal feature-attribution tests. Error inspection did not trigger relabeling or re-running alternative seeds. Next steps would separate form from function in a hierarchical taxonomy, add independently labeled examples of the weak subgenres, and run predeclared ablations on a new held-out collection.')
    newpage()
    heading('8. Reliability, limitations and responsible scope')
    para('The sample is small and purposely selected from an already nonrandom pilot. Only 53 opening pages and 25 groups are available, with just four financial groups. Large group sizes cause class-distribution shifts; a different source-family split could produce substantially different results. Readable opening pages are overrepresented, and excluded image/sparse pages are not modeled. Redaction, extraction errors, mixed packets, English-only tokenization and residual production cues further limit transfer.')
    para('Labels are single-editor AI-assisted decisions, not independently adjudicated ground truth. The source-image review improves traceability but does not remove annotation bias. The taxonomy mixes form and function for court submissions. The best observed configuration was identified using these same cross-validation results, so its score is not an unbiased final model-selection estimate. No population confidence intervals or statistical significance are claimed. The classifier does not detect allegations, identify victims, resolve names, establish guilt, or verify source assertions.')
    heading('9. Reproducibility and deliverables')
    para('The submission includes all 53 extracted opening-page texts and annotation metadata, code, fixed splits, per-fold vocabularies, raw predictions, metrics, figures and this report. No private R2 credentials, original source PDFs, full OCR evidence store or full viewer database is needed to reproduce the study. Source hashes and DOJ URLs make the inputs traceable. The frozen parent snapshot SHA-256 is 68be343f3d6bef60c3ba43749ed315c6a9d26efb334ed17b0a985632f7f9ac5d; the sample CSV hash is recorded in results/provenance.json.')
    para('From the school-project directory, create a Python 3.12 environment, install requirements.txt, run python run_experiments.py, run python -m unittest discover -s . -p test_study.py, then python build_report.py. No NLTK corpus download or network is needed after dependency installation. The requirements and dependency lock record the measured environment. A second experiment run was compared byte-for-byte for deterministic results, vocabularies and predictions; verification details are recorded separately.')
    para('Measured runtime: Python '+provenance['python']+'; '+', '.join(k+' '+v for k,v in provenance['versions'].items())+'. Seeds, configurations, input hash, group counts and fold memberships are machine-readable. Tests check group separation, complete one-time held-out coverage, text hashes, prediction/metric consistency and isolation of a held-out-only sentinel token from the learned vocabulary.')
    heading('10. Conclusions')
    para('This study turns the existing document viewer into a bounded, reproducible supervised NLP experiment. On the fixed grouped evaluation, a compact cleaned bag-of-words model was the strongest NB variant, while the combined linear SVM scored highest overall. More features were not automatically better. The most useful outcome is a traceable baseline and concrete failure modes for future data collection, rather than a claim of readiness for all Epstein Files documents.')
    heading('References and assistance disclosure')
    para('Primary data: U.S. Department of Justice, Epstein Library; per-document PDF URLs appear in data/labeled-pages.csv. Project repository: https://github.com/jorgeguiragossian/Epstein_Files. NLTK API: https://www.nltk.org/api/nltk.classify.naivebayes.html. Scikit-learn API: https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html and https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html. Assignment and rubric supplied by the student: Final_Project.pdf and Grading_Rubric.pdf.')
    para('Assistance disclosure: Codex assisted with design, source-page annotation, code, experiment execution, analysis and drafting. Independent student validation is pending. Before submission, the student should understand the code, check annotations/results and feature novelty against their labs, and follow course disclosure rules.')
    out=ROOT/'submission';out.mkdir(exist_ok=True)
    (out/'Final_Report.md').write_text('\n'.join(md),encoding='utf-8')
    def footer(canvas,doc):
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#607580'));canvas.drawRightString(558,30,str(doc.page))
    SimpleDocTemplate(str(out/'Final_Report.pdf'),pagesize=(612,792),rightMargin=54,leftMargin=54,topMargin=42,bottomMargin=48,title='Classifying Opening-Page Genres in the Epstein Files',author='Jorge Guiragossian').build(story,onFirstPage=footer,onLaterPages=footer)
    # Explicit allowlist prevents accidental publication of private evidence/credentials.
    files=[ROOT/n for n in ['README.md','LABELING_GUIDE.md','RUBRIC_MAP.md','requirements.txt','requirements-lock.txt','features.py','run_experiments.py','verify_reproduction.py','test_study.py','build_report.py'] if (ROOT/n).exists()]
    for directory in ['data','results','figures']:
        files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file())
    files.extend(out/n for n in ['Final_Report.md','Final_Report.pdf'])
    with zipfile.ZipFile(out/'Epstein_NLP_Final_Project.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):z.write(p,Path('Epstein_NLP_Final_Project')/p.relative_to(ROOT))
    print('Built report and submission archive:',out)

if __name__=='__main__':main()
