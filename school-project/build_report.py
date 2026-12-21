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
    para('This study tested whether computer programs could sort pages from the publicly available DOJ Epstein Files into three categories: correspondence, such as emails and letters; legal records, such as court orders and warrants; and financial records, such as bank statements and account reports. The project had collected 265 PDF files, but this first experiment used a smaller, deliberately selected sample of readable opening pages representing these categories. It did not label or test all 265 files. Of 54 opening pages selected for review, one was excluded because its extracted text was too garbled. The remaining 53 pages were assigned AI-assisted labels: 21 correspondence, 18 legal and 14 financial. These labels describe only the opening page of each PDF. The aim was to compare classification approaches and see whether giving a program more information improved its ability to choose the correct category. Seven versions of two types of classification program were compared with a simple rule that always chose the most common category in the training examples. Testing took place in three rounds, with different pages used for training and testing in each round. Every page was tested once on a program that had not learned from it, and closely related records were kept together to make the comparison fairer. The best-performing program, a linear support vector machine (SVM), correctly classified 43 of the 53 pages, or about 81%. Adding more information did not always improve the other programs. The small, deliberately selected sample and AI-assisted labels mean that further testing is needed before applying the approach to the full collection.')
    heading('1. Research question and project context')
    para('Can hand-engineered lexical and structural features distinguish three opening-page genres, and does combining features improve upon bag-of-words Naive Bayes? A second question compares Naive Bayes with a linear margin classifier on the same combined features. Genre routing could help users browse the existing Epstein Files viewer, but no predictions from this study are deployed there.')
    para('The submission addresses text classification, preprocessing, several feature experiments, a combined feature function, a custom structural feature function, cross-validation, precision/recall/F1, and an advanced classifier comparison. Code and annotations accompany the report.')
    heading('2. How the study sample was selected')
    para('The project collection contained 265 PDF files. Many opening pages were images or had little usable text; an initial check identified 150 with enough text to consider for this experiment. To keep this first study manageable, 54 opening pages were deliberately selected to include examples of correspondence, legal records and financial records. One financial page was excluded because its extracted text was too garbled, leaving 53 pages from 53 different PDFs. AI-assisted review assigned each page its category. The other files were not part of the classification test.')
    para('The final sample contained 21 correspondence pages, 18 legal pages and 14 financial pages. These counts were unequal because the study used a deliberately chosen selection of suitable examples, rather than selecting the same number from each category. Overall accuracy can hide weaker performance on a smaller category, so the study also reported results for each category and used a summary score that gave all three categories equal weight. This helps make the comparison fairer, but it does not remove the need for a larger, more balanced sample. These counts do not show how common each category is in the full DOJ collection.')
    newpage()
    heading('3. Label definitions and evidence')
    tab([['Class','Opening-page definition','Examples'],['correspondence','Email chain, ordinary letter, or addressed internal agency communication','EFTA00005707; EFTA02212946'],['legal','Court filing/order/warrant, transcript, regulation, or prosecution memorandum','EFTA01262895; EFTA00027884'],['financial','Bank/portfolio statement, account form, or bank Know Your Customer screening report','EFTA01280951; EFTA01294998']],[95,280,129])
    para('One example is PDF page 1 only, even when the PDF is a long or mixed packet. The labeling guide uses function for court-directed submissions: an ECF letter to a judge and an indictment-approval memorandum are legal. An email about litigation remains correspondence when its routing/message form is visible. This mixed form/function boundary is an intentional but imperfect annotation choice. Labels describe genre, not the truth of a document, wrongdoing, identities, or legal outcomes.')
    para('Codex performed the source-image and extracted-text review and recorded editorial target labels and rationales. This is AI-assisted, single-editor annotation; no independent human verification or inter-annotator agreement is claimed. Suggested routing labels were visible during review, so anchoring bias is possible. The student has not yet independently spot-checked the labels. Each retained row includes the DOJ PDF URL, PDF SHA-256, text SHA-256, page number, group and annotation rationale. The source render was consulted for genre, while only extracted text enters the classifier. Hidden text or redactions were not reconstructed.')
    heading('4. Preparing the text and choosing useful clues')
    para('First, NLTK split each page into words. I changed words to lowercase so that forms such as "Bank" and "bank" counted as the same word. I then compared versions with and without extra cleaning. Cleaning removed common words such as "the" and "and", along with selected document stamps, footers and web-address lines. The aim was to reduce noise and help the algorithm focus on clues to document type; testing showed whether this actually helped.')
    para('The first feature function, bag_of_words_features, recorded whether each of the 500 or 1,000 most common training words appeared on a page. Comparing these vocabulary sizes tested whether extra words helped or added noise. A second function, bigram_features, added 500 common word pairs to capture clues that single words might miss. In cleaned text, these pairs were formed after common words were removed. Each vocabulary was chosen using training pages only, so test pages could not influence what the program learned.')
    para('The custom structure_features function looked beyond word choice. It measured ten text patterns, including line length, use of numbers and currency symbols, and email headings such as "From:". These may help distinguish a bank statement from an email or a court document. The measurements became 29 yes/no clues using rules fixed before testing. The full rules are in features.py.')
    para('Finally, combined_features brought the word, word-pair and structure clues together to test whether they worked better in combination. These feature functions were written explicitly rather than supplied by an automatic text-conversion tool. Separately stored document IDs, category labels and review notes were not used as clues. Names and some repeated wording remained in the page text and could still affect predictions.')
    newpage()
    heading('5. How the classification approaches were tested')
    para('I compared two types of classifier: Naive Bayes (NB), which learns how strongly words and other clues are associated with each category, and a linear support vector machine (SVM), which learns boundaries between categories. I tested six NB versions and one SVM version. The settings were fixed before testing; the code records the exact values.')
    tab([['Version','Clues used'],['NB raw 1000 words','1,000 common words, without extra cleaning'],['NB clean 500 words','500 common words after cleaning'],['NB clean 1000 words','1,000 common words after cleaning'],['NB words + bigrams','1,000 cleaned words plus 500 word pairs'],['NB words + structure','1,000 cleaned words plus text-pattern clues'],['NB combined','Cleaned words, word pairs and text-pattern clues'],['SVM combined','The same combined clues used by NB combined']],[155,349])
    para('All seven versions used the same three training/testing rounds. Each page was tested once using a classifier trained on the other pages. Closely related records, such as repeated bank-statement forms, stayed together so that the classifier could not learn from one copy and be tested on a similar one. This produced unequal round sizes: 31 training / 22 test pages, 33 / 20, and 42 / 11. Every round included all three categories. C / F / L below means correspondence / financial / legal.')
    tab(fold_table,[45,165,165,129])
    para('The main score, macro-F1, balances two questions: how often a category prediction is correct (precision), and how many pages in that category the classifier finds (recall). It gives each category equal weight. Accuracy measures the share of all pages classified correctly. Section 6 compares all seven versions using these measures. Comparing the two combined versions also tests the classifiers using identical clues.')
    para('Related groups varied in size, so the results can change with the mix of pages in each round. The round-to-round spread is reported as SD, or standard deviation; it is not a confidence interval. I kept the original rounds rather than changing them to improve the scores. There was no additional, separate final test set.')
    para('For context, a simple baseline always chose the most common training category. It scored poorly because the category mix differed between training and testing. Its low score alone does not establish that the other approaches will work well on new collections.')
    newpage()
    heading('6. Results')
    tab(table,[155,65,65,78,141])
    picture('model-comparison.png',504,252)
    newpage()
    heading('6. Results (continued)')
    para('More information did not automatically lead to better results. The strongest Naive Bayes version used 500 common words after cleaning, with a macro-F1 score of 0.560. Using a larger vocabulary or adding word pairs did not improve on that result. Text-pattern clues helped one version, but combining every type of clue still performed worse than the simpler 500-word version. Extra clues may have added noise in this small sample, although this test does not establish the cause.')
    para('The SVM performed best overall, correctly classifying 43 of 53 pages, or about 81%. It also beat Naive Bayes when both used exactly the same combined clues: 43 correct pages versus 29. This makes SVM a promising choice for further testing. However, only one SVM version was tested, so the study cannot show which of its clue types contributed most to its success. A larger, separate sample is needed to check whether the advantage holds.')
    tab(class_table,[140,91,91,91,91])
    para('The table shows where the SVM succeeded and struggled. It correctly identified 20 of 21 correspondence pages, 15 of 18 legal pages and only 8 of 14 financial pages. In other words, its overall 81% accuracy hides a weaker result for financial records. "Support" is the number of test pages in each category. Precision measures how often a category prediction was correct; recall measures how many pages in that category were found; F1 balances the two.')
    para('The financial mistakes involved three Know Your Customer forms, which banks use to screen customers, and three bank statements. Repeated statement forms also account for a large share of the small financial sample, so these results should not be treated as a broad test of all financial records. The three testing rounds reused training pages and are not three independent studies.')
    newpage()
    heading('7. Error analysis')
    picture('svm-confusion.png',330,220)
    para('Rows are editorial targets and columns predictions, ordered correspondence, financial, legal. The SVM made ten errors: one correspondence page predicted legal, six financial pages misclassified (three as legal and three as correspondence), and three legal pages predicted correspondence. The CSV records all out-of-fold predictions for every configuration, including correct cases.')
    tab([['Page-1 source','Target -> SVM prediction','Interpretation'],['EFTA01294998 / EFTA01296188 / EFTA01297550','financial -> legal','All three bank Know Your Customer forms; legal/compliance language and numbered instructions overlap with legal prose.'],['EFTA00005707','correspondence -> legal','Addressed agency communication has investigative prose rather than typical email styling.'],['EFTA00039826','legal -> correspondence','Court-directed ECF letter looks like correspondence; exposes the function/form boundary.'],['EFTA02857524','legal -> correspondence','Prosecution memorandum has To/From routing; also tests the chosen genre boundary.'],['EFTA00009329','legal -> correspondence','A transcript continuation lacks the typical court-title opening.'],['EFTA01285058 / EFTA01285834 / EFTA01288154','financial -> correspondence','Statement openings contain names/address blocks; their statement family is wholly held out.']],[135,125,244])
    para('Reviewing the misclassified pages suggests possible reasons for the mistakes, but it does not prove why the classifier made them. I kept the original labels and test groups rather than changing them to improve the scores. Future work could distinguish what a document looks like from what it is used for, add more independently labeled examples of the types the classifier struggled with, and test each type of clue separately on new pages.')
    newpage()
    heading('8. What the results can and cannot tell us')
    para('This small test used 53 deliberately selected opening pages, not a random sample of the full Epstein Files. Related records stayed together in 25 groups, with financial records coming from just four groups. This made testing fairer but produced an uneven mix of categories across rounds. Different test groups could produce different results. Because the study favored readable pages, the scores do not show how well the classifiers handle image-only pages, garbled text or entire long PDFs. Redactions and non-English material could also cause difficulties.')
    para('AI-assisted labels could contain mistakes, and some category boundaries were open to interpretation. For example, a court-submitted letter was labeled legal because of its purpose, despite looking like correspondence. The strongest classifier was selected using these same test results, so it needs a further check on new pages. These scores describe this sample and do not establish performance across the full release. The task sorts pages by document type; it does not verify their contents or draw conclusions about anyone named in them.')
    heading('9. How to repeat the study')
    para('The submission ZIP includes the 53 page texts, their labels, the Python code, results, charts and this report. No original PDFs or private accounts are needed. To repeat the study:')
    para('1. Unzip the submission and open the Epstein_NLP_Final_Project folder in a terminal.')
    para('2. Follow README.md to set up a Python 3.12 environment. Use that environment for the commands below.')
    para('3. Install the required packages: python -m pip install -r requirements-lock.txt')
    para('4. Run the classification experiments: python run_experiments.py. This saves the predictions and scores in the results folder.')
    para('5. Check the study files and testing setup: python -m unittest discover -s . -p test_study.py')
    para('6. Rebuild the charts, report and submission ZIP: python build_report.py')
    para('After package installation, the study runs offline. A second run reproduced the scores and predictions exactly.')
    zip_url='https://github.com/jorgeguiragossian/Epstein_Files/raw/refs/heads/main/school-project/submission/Epstein_NLP_Final_Project.zip'
    zip_label='Download the submission ZIP from the public GitHub repository.'
    md.append(f'[{zip_label}]({zip_url})\n')
    story.append(Paragraph(f'<link href="{html.escape(zip_url,quote=True)}" color="#176a9b"><u>{zip_label}</u></link>',styles['BodyStudy']))
    heading('10. Conclusions')
    para('This study compared seven approaches to sorting 53 opening pages into correspondence, legal and financial records. The SVM performed best, correctly classifying 43 pages, or about 81%. The strongest Naive Bayes version used 500 common words after cleaning. Adding more words or clues did not always improve results, showing why simpler and more complex approaches both need testing.')
    para('The main challenges were unreadable text, repeated document formats and pages that could fit more than one category. Future work should use a larger, more varied sample, have people check the labels, and test the strongest approach on new documents. Financial records need particular attention because they were the hardest category to identify.')
    viewer_url='https://jorgeguiragossian.github.io/Epstein_Files/'
    viewer_text='Separately, the Epstein Files viewer, which I built to help users explore the collection, uses NLP techniques to process and organize the 265-PDF sample: '
    md.append(viewer_text+f'[Open the viewer]({viewer_url}).\n')
    story.append(Paragraph(html.escape(viewer_text)+f'<link href="{viewer_url}" color="#176a9b"><u>Open the viewer</u></link>.',styles['BodyStudy']))
    newpage()
    heading('References and assistance disclosure')
    references=[
        ('U.S. Department of Justice: Epstein Library','https://www.justice.gov/epstein','Primary source collection.'),
        ('Epstein Files project repository','https://github.com/jorgeguiragossian/Epstein_Files','Study code and submission files.'),
        ('Study texts, labels and source-document links','https://github.com/jorgeguiragossian/Epstein_Files/blob/main/school-project/data/labeled-pages.csv','The 53 opening-page inputs and their annotations.'),
        ('NLTK: Naive Bayes classifier documentation','https://www.nltk.org/api/nltk.classify.naivebayes.html',''),
        ('Scikit-learn: StratifiedGroupKFold documentation','https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html','Grouped training/testing splits.'),
        ('Scikit-learn: LinearSVC documentation','https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html','Linear support vector machine classifier.'),
        ('Course materials: Final_Project.pdf and Grading_Rubric.pdf',None,'Provided for this project; no public link.'),
    ]
    for number,(label,url,note) in enumerate(references,1):
        md.append(f'{number}. '+(f'[{label}]({url})' if url else label)+(f'. {note}' if note else '.')+'\n')
        linked=f'<link href="{html.escape(url,quote=True)}" color="#176a9b"><u>{html.escape(label)}</u></link>' if url else html.escape(label)
        story.append(Paragraph(f'{number}. '+linked+(f'. {html.escape(note)}' if note else '.'),styles['BodyStudy']))
    para('Assistance disclosure: Codex assisted with design, source-page annotation, code, experiment execution, analysis and drafting.')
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
