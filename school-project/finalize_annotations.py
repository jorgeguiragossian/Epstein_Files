"""Export recorded editorial decisions after visual source review; not a classifier."""
import csv, hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent

FAMILIES = {
 'legal_indictments': '00008874 00008998 00009747',
 'legal_court_orders': '00009654 00009658 00009664 00018844 00075976',
 'legal_transcripts': '00009329 00027884',
 'legal_pen_applications': '01262784 01262791 01262798',
 'legal_search_warrants': '01262895 01263093',
 'financial_db_statements': '01285058 01285834 01285837 01286095 01287122 01288145 01288148 01288151 01288154',
 'financial_kyc': '01294998 01296188 01297550',
 'correspondence_private_exports': '02212883 02212946 02213471 02215611 02218452',
 'correspondence_referral_followups': '02731477 02731484 02731593 02731646 02731729',
}
REASONS = {
 'legal_indictments': 'Court caption and indictment heading on opening page.',
 'legal_court_orders': 'Court caption and order language on opening page.',
 'legal_transcripts': 'Hearing transcript cover or line-numbered Q/A transcript.',
 'legal_pen_applications': 'Court-directed pen-register application with statutory references.',
 'legal_search_warrants': 'Search and seizure warrant form with court caption.',
 'financial_db_statements': 'Bank account summary and transaction/balance table.',
 'financial_kyc': 'Bank AML due-diligence search checklist with KYC instructions.',
 'correspondence_private_exports': 'Visible addressed email headers and message/reply text.',
 'correspondence_referral_followups': 'Email headers and referral/follow-up messages; memo appears within an email.',
 'EFTA00009794': 'Numbered regulation extract, rather than addressed correspondence.',
 'EFTA00039826': 'Letter submitted BY ECF to a judge: legal function takes priority over letter layout.',
 'EFTA02857524': 'Prosecution memorandum seeking approval of an indictment: legal function.',
 'EFTA01280951': 'Fifth Third bank statement with account summary and transaction tables.',
 'EFTA01291697': 'Portfolio statement with account value and asset allocation tables.',
 'EFTA00005707': 'Addressed internal agency communication with To/From routing and synopsis.',
}

def main():
    bundle = json.loads((ROOT/'private/pilot-snapshot.json').read_text(encoding='utf-8'))
    queue = list(csv.DictReader((ROOT/'data/review-queue.csv').open(encoding='utf-8')))
    mapping = {'EFTA'+i: group for group, ids in FAMILIES.items() for i in ids.split()}
    labels = []
    for row in queue:
        fid = row['file_id']; group = mapping.get(fid, fid)
        row.update(gold_label=row['suggested_label'], group_id=group,
                   reviewer='Codex (AI-assisted editorial source review)',
                   rationale=REASONS.get(group, REASONS.get(fid, 'Visible From/To/Subject or Date headers and addressed email/reply text.')))
        if fid == 'EFTA00083989':
            row.update(gold_label='exclude_ocr', rationale='Source image is a bank account application, but native text is dominated by garbled extraction; excluded before evaluation.')
            continue
        d = bundle['documents'][fid]; text = d['pages'][0]['text']
        labels.append(dict(file_id=fid, pdf_page=1, label=row['gold_label'], group_id=group,
                           reviewer=row['reviewer'], rationale=row['rationale'], source_url=d['url'],
                           source_pdf_sha256=d['sha256'], text_sha256=hashlib.sha256(text.encode()).hexdigest(), text=text))
    for path, rows in [('review-queue.csv', queue), ('labeled-pages.csv', labels)]:
        with (ROOT/'data'/path).open('w', newline='', encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print('Exported', len(labels), 'source-reviewed opening pages; excluded one unusable native-text application.')

if __name__ == '__main__': main()
