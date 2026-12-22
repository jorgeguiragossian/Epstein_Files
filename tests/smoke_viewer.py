"""Integration smoke check against a running local pilot viewer."""
import json
import argparse
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:8765'


def get(path):
    with urlopen(BASE + path,timeout=10) as response:
        return json.load(response)


def main():
    overview = get('/api/overview')
    assert overview['documents'] == 265 and overview['pages'] == 3434
    for fid,scope in [('EFTA00004105',[1,2,51,52]),('EFTA00004250',[1,2,97,98]),
                      ('EFTA00005878',[1,2,20,21]),('EFTA02731260',[1,2,37,40,59,80,81])]:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None
        assert review['inspected_pdf_pages']==scope
        assert get(f'/api/search?q={fid}&date_status=unreviewed')['total_documents']==0
    for fid,day in [('EFTA00004105','2025-03-10'),('EFTA00004105','2005-10-24'),
                    ('EFTA00004250','2020-07-27'),('EFTA00005878','2019-03-19'),
                    ('EFTA02731260','2012-05-10'),('EFTA02731260','2012-06-14')]:
        assert get(f'/api/search?q={fid}&date_from={day}&date_to={day}')['total_documents']==0
    for fid in ['EFTA00003380','EFTA00003441','EFTA00008425','EFTA00008433','EFTA00008449','EFTA00008457']:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None
        assert review['inspected_pdf_pages']==[1]
        assert get(f'/api/search?q={fid}&date_status=unreviewed')['total_documents']==0
        assert get(f'/api/search?q={fid}&date_from=2025-03-11&date_to=2025-03-11')['total_documents']==0
    for fid in ['EFTA00003159','EFTA00003167','EFTA00003175','EFTA00003183','EFTA00003191','EFTA00003199','EFTA00003207']:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None
        assert review['inspected_pdf_pages']==[1]
        assert get(f'/api/search?q={fid}&date_status=unreviewed')['total_documents']==0
        assert get(f'/api/search?q={fid}&date_from=2019-07-06&date_to=2019-07-06')['total_documents']==0
    for fid in ['EFTA00000009','EFTA00000017','EFTA00000025','EFTA00000033','EFTA00000041','EFTA00000050']:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None
        assert review['inspected_pdf_pages']==[1]
        assert get(f'/api/search?q={fid}&date_from=2019-07-06&date_to=2019-07-06')['total_documents']==0
    for fid,day in [('EFTA00000001','2019-07-06'),('EFTA00008409','2025-03-11')]:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['primary_date']==day and review['date_type']=='report'
        assert review['inspected_pdf_pages']==[1]
        assert get(f'/api/search?q={fid}&date_from={day}&date_to={day}')['total_documents']==1
    for fid,scope in [('EFTA00003927',[1,2]),('EFTA00039025',[1,2,127,128]),('EFTA02731465',list(range(1,9)))]:
        review=get(f'/api/documents/{fid}')['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None
        assert review['inspected_pdf_pages']==scope
    for fid,day in [('EFTA00003927','2020-07-27'),('EFTA00039025','2023-06-01'),
                    ('EFTA00039025','2019-08-10'),('EFTA00008409','2017-07-24'),('EFTA00000002','2019-07-06')]:
        assert get(f'/api/search?q={fid}&date_from={day}&date_to={day}')['total_documents']==0
    log=get('/api/documents/EFTA00009428')['date_review']
    assert log['primary_date']=='2006-07-19' and log['date_type']=='report'
    assert log['inspected_pdf_pages']==list(range(1,13))
    assert get('/api/search?q=EFTA00009428&date_from=2006-07-19&date_to=2006-07-19')['total_documents']==1
    for fid,scope in [('EFTA00009016',[1,2,99,100]),('EFTA00009116',[1,9,112,113]),
                      ('EFTA00009329',[1,2,98,99]),('EFTA00009622',list(range(1,11)))]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None and review['inspected_pdf_pages']==scope
    for fid,day in [('EFTA00009116','2020-04-30'),('EFTA00009016','2019-10-18'),
                    ('EFTA00009116','2019-10-18'),('EFTA00009329','2019-10-18'),
                    ('EFTA00009428','2006-04-25'),('EFTA00009622','2006-07-19')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,day,kind,scope in [('EFTA00009550','2007-05-08','transcript_session',[1,2,34,35,36]),
                             ('EFTA00039295','2008-01-24','report',[1,2,17]),
                             ('EFTA02731023','2023-07-24','letter',[1,13,16])]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']==kind and review['inspected_pdf_pages']==scope
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,scope in [('EFTA00006055',[1,2,10,11]),('EFTA00009676',[1,2,36,37])]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None and review['inspected_pdf_pages']==scope
    for fid,day in [('EFTA00006055','2019-10-15'),('EFTA00009676','2008-04-01'),
                    ('EFTA00009550','2007-05-23'),('EFTA00039295','2008-02-11'),('EFTA02731023','2023-09-01')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,day,kind,scope in [('EFTA00008599','2019-06-18','presentation',[1,32]),
                             ('EFTA00008716','2020-06-29','presentation',[1,28]),
                             ('EFTA00009664','2020-07-30','court_filing',[1,12])]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']==kind and review['inspected_pdf_pages']==scope
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid in ['EFTA00008874','EFTA00008998']:
        review=get('/api/documents/'+fid)['date_review']
        assert review['status']=='uncertain' and review['primary_date'] is None and review['inspected_pdf_pages']==[1,17,18]
        assert get('/api/search?q='+fid+'&date_from=1958-09-25&date_to=1958-09-25')['total_documents']==0
    assert get('/api/search?q=EFTA00008599&date_from=2004-09-16&date_to=2004-09-16')['total_documents']==0
    for month,first,last in [(1,88,94),(2,81,87),(12,1,9)]:
        result=get(f'/api/search?q=EFTA01291697&period_from=2015-{month:02d}-01&period_to=2015-{month:02d}-01')
        assert result['results'][0]['matching_pages']==list(range(first,last+1))
        assert result['period_scope']==dict(reviewed_page_documents=1,whole_document_fallback_documents=0)
    fallback=get('/api/search?q=EFTA01283668&period_from=2018-06-30&period_to=2018-06-30')
    assert fallback['results'][0]['reporting_period_scope']['mode']=='whole_document_fallback'
    assert fallback['results'][0]['matching_pages']==list(range(1,15))
    unresolved=get('/api/documents/EFTA01283668')['source_quality_review']
    assert unresolved['reporting_period_boundary_review']['status']=='unresolved'
    assert 'reporting_period_page_review' not in unresolved
    for fid,count in [('EFTA01280951',2),('EFTA01285058',3),('EFTA01285834',3),('EFTA01285837',4),
                      ('EFTA01286095',2),('EFTA01287122',4),('EFTA01288145',3),('EFTA01288148',3),
                      ('EFTA01288151',3),('EFTA01288154',3)]:
        quality=get('/api/documents/'+fid)['source_quality_review']
        assert quality['reporting_period_page_review']['inspected_pdf_pages']==list(range(1,count+1))
        period=next(o for o in quality['date_observations'] if o.get('page_scope'))
        assert period['page_scope']==dict(pdf_page_start=1,pdf_page_end=count)
        assert get('/api/search?q='+fid+'&period_from='+period['period_start']+'&period_to='+period['period_end'])['results'][0]['reporting_period_scope']['mode']=='reviewed_pages'
    cloud=get('/api/words?date_basis=reporting_period&date_from=2015-02-01&date_to=2015-02-28')
    assert cloud['period_scope']['reviewed_page_documents']==1
    assert all(81<=source['page']<=87 for term in cloud['terms'] for source in term['sources'] if source['file_id']=='EFTA01291697')
    warrant=get('/api/documents/EFTA01263093')['date_review']
    assert warrant['primary_date']=='2020-06-26' and warrant['date_type']=='court_order' and warrant['inspected_pdf_pages']==list(range(1,10))
    faint=get('/api/documents/EFTA01262895')['date_review']
    assert faint['status']=='uncertain' and faint['primary_date'] is None and faint['inspected_pdf_pages']==list(range(1,6))
    for fid,day in [('EFTA01262895','2019-07-12'),('EFTA01263093','2019-07-06'),('EFTA01263093','2020-07-06')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,count in [('EFTA00003948',3),('EFTA00004051',4),('EFTA00006371',3),('EFTA00008417',1),('EFTA00008441',1)]:
        r=get('/api/documents/'+fid)['date_review']
        assert r['status']=='uncertain' and r['primary_date'] is None and r['inspected_pdf_pages']==list(range(1,count+1))
    for fid,day in [('EFTA00003948','2020-07-27'),('EFTA00008417','2019-08-12')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,day,kind in [('EFTA00008863','2021-03-29','presentation'),('EFTA00009654','2021-11-24','court_filing'),('EFTA00009658','2019-07-25','court_filing')]:
        r=get('/api/documents/'+fid)['date_review']
        assert r['primary_date']==day and r['date_type']==kind
    for fid in ['EFTA00006104','EFTA00008870']:
        assert get('/api/documents/'+fid)['date_review']['status']=='uncertain'
    for fid,day in [('EFTA00008863','2002-10-07'),('EFTA00008870','2005-04-11'),('EFTA00009658','2019-07-24')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,day in [('EFTA01263329','2019-01-08'),('EFTA01264396','2019-06-18')]:
        assert get('/api/documents/'+fid)['date_review']['primary_date']==day
    for fid in ['EFTA00009794','EFTA01262782','EFTA02731414']:
        assert get('/api/documents/'+fid)['date_review']['status']=='uncertain'
    for fid,day in [('EFTA00009794','2022-11-14'),('EFTA01262782','2020-07-02'),('EFTA01262782','2020-07-22'),('EFTA01263329','2018-12-31'),('EFTA01264396','2005-01-01')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,scope,ocrpages in [('EFTA01288154',[1,2,3],[1,2]),('EFTA01291697',[1,9,10,35,48,59,88,94],[1,10]),('EFTA01294998',[1,2],[1]),('EFTA01296188',[1,2,3,17,24,32],[1]),('EFTA01297550',[1,2,9,14,15],[1])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']==('dated' if fid=='EFTA01296188' else 'uncertain') and doc['source_quality_review']['inspected_pdf_pages']==scope
        ocr=doc['source_quality_review']['ocr_assessment']
        assert ocr['inspected_pdf_pages']==ocrpages and ocr['native_replacement_accepted'] is False
        assert get('/api/emails?document='+fid)['total_groups']==0
    assert get('/api/documents/EFTA01296188')['date_review']['primary_date']=='2017-06-16'
    for fid,day in [('EFTA01291697','2015-12-31'),('EFTA01288154','2018-12-31'),('EFTA01294998','2015-02-11'),('EFTA01297550','1950-02-23')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    assert len(get('/api/documents/EFTA01291697')['source_quality_review']['date_observations'])==12
    assert get('/api/search?q=EFTA01291697&period_from=2015-01-01&period_to=2015-01-01')['total_documents']==1
    assert get('/api/search?q=EFTA01291697&period_from=2016-01-01&period_to=2016-01-01')['total_documents']==0
    for fid,scope in [('EFTA00082132',[1,2]),('EFTA00083354',[1]),('EFTA00083989',[1]),('EFTA00084759',[1]),('EFTA00085769',[1])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']==('uncertain' if fid=='EFTA00083989' else 'dated') and doc['source_quality_review']['inspected_pdf_pages']==scope
        if fid in ('EFTA00083354','EFTA00083989','EFTA00085769'):
            assert doc['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    for fid,count in [('EFTA00082132',3),('EFTA00083354',2),('EFTA00083989',0),('EFTA00084759',1),('EFTA00085769',1)]:
        assert get('/api/emails?document='+fid)['total_groups']==count
    for fid,day in [('EFTA00082132','2019-08-20'),('EFTA00083354','2020-04-12'),('EFTA00084759','2018-12-18'),('EFTA00085769','2021-07-29')]:
        assert get('/api/documents/'+fid)['date_review']['primary_date']==day
    for fid,day in [('EFTA00082132','2019-08-15'),('EFTA00083354','2020-04-11'),('EFTA00085769','2021-07-30'),('EFTA00083989','2010-03-01')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,scope in [('EFTA02218281',[1]),('EFTA02218452',[1,2,3]),('EFTA02218620',[1,2,3]),('EFTA02218785',[1,2]),('EFTA02218986',[1])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']=='dated' and doc['source_quality_review']['inspected_pdf_pages']==scope
        if fid!='EFTA02218281':
            quality=doc['source_quality_review']['ocr_assessment']
            assert quality['inspected_pdf_pages']==[1] and quality['native_replacement_accepted'] is False
    for fid,count in [('EFTA02218281',2),('EFTA02218452',1),('EFTA02218620',1),('EFTA02218785',1),('EFTA02218986',1)]:
        assert get('/api/emails?document='+fid)['total_groups']==count
    short_records=[r['representative'] for r in get('/api/emails?document=EFTA02218281')['results']]
    short=next(r for r in short_records if r['id']=='098625dd7756a79ff701')
    assert not short['body'] and not short.get('body_partition') and short['source_review']['boundary_status']=='short_reply_body_omitted_by_parser'
    assert 'ok' in get('/api/documents/EFTA02218281')['page']['text'].splitlines()[4]
    absence=get('/api/emails?document=EFTA02218986')['results'][0]['representative']
    assert absence['source_review']['boundary_status']=='automatic_absence_notice_candidate' and absence['body_partition']
    for fid,day in [('EFTA02218281','2017-08-04'),('EFTA02218452','2017-08-11'),('EFTA02218620','2017-07-06'),('EFTA02218785','2017-08-17'),('EFTA02218986','2017-06-26')]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']=='email_sent'
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA02218452','2017-08-12'),('EFTA02218452','2017-08-13'),('EFTA02218620','2017-07-09'),('EFTA02218986','2017-06-25'),('EFTA02218986','2017-07-02'),('EFTA02218986','2017-07-03')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,scope in [('EFTA02730274',[1,48,96,97,99,145,193,194]),('EFTA02731486',[1,2]),('EFTA02731632',[1]),('EFTA02731732',[1]),('EFTA02858491',[1,2,3,4])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']==('uncertain' if fid=='EFTA02730274' else 'dated')
        assert doc['source_quality_review']['inspected_pdf_pages']==scope
    for fid,scope in [('EFTA02730274',[1,193,194]),('EFTA02731632',[1]),('EFTA02731732',[1])]:
        quality=get('/api/documents/'+fid)['source_quality_review']['ocr_assessment']
        assert quality['inspected_pdf_pages']==scope and quality['native_replacement_accepted'] is False
    for fid,count in [('EFTA02731486',5),('EFTA02731632',2),('EFTA02731732',4)]:
        result=get('/api/emails?document='+fid)
        assert result['total_groups']==count and all(r['representative']['body_partition'] for r in result['results'])
    for fid,day,role in [('EFTA02731486','2023-05-30','email_sent'),('EFTA02731632','2023-08-02','email_sent'),('EFTA02731732','2024-03-06','email_sent'),('EFTA02858491','2019-08-30','report')]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']==role
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA02730274','2025-03-12'),('EFTA02731632','2023-08-01'),('EFTA02731732','2024-03-05'),('EFTA02858491','2019-08-20'),('EFTA02858491','2019-08-21')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,scope,ocr_scope in [('EFTA01262798',[1,2,3,4,5,6,7],[4,7]),('EFTA01280446',[1,2],[1,2]),('EFTA01282041',[1],[1]),('EFTA01285834',[1,2,3],[1,2]),('EFTA01288145',[1,2,3],[1,2])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']==('dated' if fid=='EFTA01282041' else 'uncertain')
        quality=doc['source_quality_review']
        assert quality['inspected_pdf_pages']==scope
        assert quality['ocr_assessment']['inspected_pdf_pages']==ocr_scope
        assert quality['ocr_assessment']['native_replacement_accepted'] is False
        assert get('/api/emails?document='+fid)['total_groups']==0
    for fid,day in [('EFTA01262798','2020-01-08'),('EFTA01262798','2020-01-07'),('EFTA01285834','2015-11-30'),('EFTA01288145','2018-12-31'),('EFTA01282041','2019-04-19')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    report=get('/api/documents/EFTA01282041')
    assert report['date_review']['primary_date']=='2019-07-11' and report['date_review']['date_type']=='report'
    assert report['source_quality_review']['date_observations'][0]['role']=='report_generation_date'
    assert get('/api/search?q=EFTA01282041&date_from=2019-07-11&date_to=2019-07-11')['total_documents']==1
    for fid,day,after in [('EFTA01285834','2015-11-30','2015-12-01'),('EFTA01288145','2018-12-31','2019-01-01')]:
        assert get('/api/search?q='+fid+'&period_from='+day+'&period_to='+day)['total_documents']==1
        assert get('/api/search?q='+fid+'&period_from='+after+'&period_to='+after)['total_documents']==0
    for fid,scope in [('EFTA00009767',[1,2,4,7,8]),('EFTA00019486',[1]),('EFTA00027912',[1,2,3,4]),('EFTA00033966',[1,2,7,12,13]),('EFTA00039021',[1])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']==('uncertain' if fid in ('EFTA00009767','EFTA00033966') else 'dated')
        assert doc['source_quality_review']['inspected_pdf_pages']==scope
    for fid,scope in [('EFTA00009767',[1,7,8]),('EFTA00027912',[1,2]),('EFTA00033966',[1,7,13])]:
        assessment=get('/api/documents/'+fid)['source_quality_review']['ocr_assessment']
        assert assessment['inspected_pdf_pages']==scope and assessment['native_replacement_accepted'] is False
    for fid,count in [('EFTA00019486',2),('EFTA00027912',6),('EFTA00039021',0)]:
        result=get('/api/emails?document='+fid)
        assert result['total_groups']==count
        assert all(r['representative']['body_partition'] for r in result['results'])
    for fid,day in [('EFTA00019486','2021-03-25'),('EFTA00027912','2019-12-10'),('EFTA00039021','2023-10-10')]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']=='email_sent'
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA00009767','2019-08-09'),('EFTA00019486','2021-03-24'),('EFTA00019486','2021-03-08'),('EFTA00027912','2019-12-09'),('EFTA00027912','2019-01-10'),('EFTA00033966','2019-07-08')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,scope in [('EFTA00039190',[1,2,9,17,18]),('EFTA00065581',[1,2]),('EFTA00072577',[1]),('EFTA00077539',[1,2,3,4]),('EFTA00082123',[1])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']=='dated'
        assert doc['source_quality_review']['inspected_pdf_pages']==scope
        assert 'ocr_assessment' not in doc['source_quality_review']
    for fid in ['EFTA00072577','EFTA00082123']:
        result=get('/api/emails?document='+fid)
        assert result['total_groups']==2 and all(r['representative']['body_partition'] for r in result['results'])
    for fid,day,role,page in [('EFTA00039190','2016-11-23','report',1),('EFTA00065581','2020-12-07','letter',2),('EFTA00072577','2019-10-09','email_sent',1),('EFTA00077539','2019-08-20','communication',1),('EFTA00082123','2019-08-13','email_sent',1)]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['primary_date']==day and review['date_type']==role and review['evidence_page']==page
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA00077539','2019-09-10'),('EFTA00077539','2019-01-01'),('EFTA00072577','2019-10-08'),('EFTA00072577','2019-07-08')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,count in [('EFTA02212889',1),('EFTA02214100',1),('EFTA02215608',2),('EFTA02217059',1),('EFTA02218277',2)]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']=='dated' and doc['date_review']['date_type']=='email_sent'
        if fid!='EFTA02218277':
            assessment=doc['source_quality_review']['ocr_assessment']
            assert assessment['inspected_pdf_pages']==[1] and assessment['native_replacement_accepted'] is False
        emails=get('/api/emails?document='+fid)
        assert emails['total_groups']==count
        assert all(r['representative']['body_partition'] for r in emails['results'])
    assert get('/api/search?q=EFTA02215608&date_from=2017-06-08&date_to=2017-06-08')['total_documents']==0
    for fid,day in [('EFTA02212889','2017-05-18'),('EFTA02214100','2017-05-29'),('EFTA02215608','2017-06-13'),('EFTA02217059','2017-06-20'),('EFTA02218277','2017-07-05')]:
        assert get('/api/documents/'+fid)['date_review']['primary_date']==day
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA02212889','2017-05-19'),('EFTA02214100','2016-03-11'),('EFTA02217059','2017-07-01'),('EFTA02218277','2017-05-07')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    for fid,day,role in [('EFTA02730271','2022-03-21','report'),('EFTA02731484','2023-07-21','email_sent'),('EFTA02731630','2024-03-05','email_sent'),('EFTA02731729','2021-08-17','email_sent'),('EFTA02858495','2019-10-22','report')]:
        review=get('/api/documents/'+fid)['date_review']
        assert review['status']=='dated' and review['primary_date']==day and review['date_type']==role
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid in ['EFTA02730271','EFTA02731630','EFTA02731729']:
        assessment=get('/api/documents/'+fid)['source_quality_review']['ocr_assessment']
        assert assessment['inspected_pdf_pages']==[1] and assessment['native_replacement_accepted'] is False
    assert get('/api/search?q=EFTA02730271&date_from=2022-01-19&date_to=2022-01-19')['total_documents']==0
    assert get('/api/search?q=EFTA02731630&date_from=2024-03-04&date_to=2024-03-04')['total_documents']==0
    assert get('/api/search?q=EFTA02731729&date_from=2021-08-16&date_to=2021-08-16')['total_documents']==0
    assert get('/api/search?q=EFTA02858495&date_from=2019-10-21&date_to=2019-10-21')['total_documents']==0
    assert get('/api/search?q=EFTA02858495&date_from=2019-10-16&date_to=2019-10-16')['total_documents']==0
    for fid,count in [('EFTA02731484',2),('EFTA02731630',6),('EFTA02731729',4)]:
        result=get('/api/emails?document='+fid)
        assert result['total_groups']==count
        assert all(r['representative']['body_partition'] for r in result['results'])
    for fid,scope in [('EFTA02212885',[1]),('EFTA02214101',[1]),('EFTA02215611',[1]),('EFTA02217061',[1,2])]:
        doc=get('/api/documents/'+fid)
        assert doc['date_review']['status']=='dated'
        assert doc['date_review']['date_type']=='email_sent'
        assert doc['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==scope
        assert doc['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert get('/api/documents/EFTA02218279')['date_review']['status']=='uncertain'
    for fid,day in [('EFTA02212885','2017-04-24'),('EFTA02214101','2017-05-22'),('EFTA02215611','2017-06-21'),('EFTA02217061','2017-06-16')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==1
    for fid,day in [('EFTA02212885','2017-04-27'),('EFTA02214101','2017-05-21'),('EFTA02217061','2017-06-15'),('EFTA02217061','2017-06-20')]:
        assert get('/api/search?q='+fid+'&date_from='+day+'&date_to='+day)['total_documents']==0
    alert=get('/api/emails?document=EFTA02218279')['results'][0]['representative']
    assert alert['source_review']['boundary_status']=='calendar_alert_not_correspondence'
    assert not alert.get('body_partition') and not alert['source_review']['contact_count_eligible']
    assert get('/api/search?q=EFTA02218279&date_from=2017-08-14&date_to=2017-08-14')['total_documents']==0
    order=get('/api/documents/EFTA01262791?page=7')
    assert order['date_review']['status']=='uncertain'
    assert get('/api/documents/EFTA01280448')['date_review']['status']=='uncertain'
    assert get('/api/documents/EFTA01282042')['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA01262791&date_from=2020-01-02&date_to=2020-01-02')['total_documents']==0
    statement=get('/api/documents/EFTA01285837')
    assert statement['date_review']['status']=='uncertain'
    assert statement['source_quality_review']['date_observations'][0]['period_start']=='2015-11-01'
    assert get('/api/search?q=EFTA01285837&period_from=2015-11-30&period_to=2015-11-30')['total_documents']==1
    assert get('/api/search?q=EFTA01285837&period_from=2015-12-01&period_to=2015-12-01')['total_documents']==0
    assert get('/api/search?q=EFTA01288148&period_from=2018-12-31&period_to=2018-12-31')['total_documents']==1
    assert get('/api/search?q=EFTA01288148&period_from=2019-01-01&period_to=2019-01-01')['total_documents']==0
    assert order['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[7]
    assert order['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert get('/api/documents/EFTA01280448?page=2')['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1,2]
    assert get('/api/documents/EFTA01282042')['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1]
    assert get('/api/documents/EFTA01285837')['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1,2]
    assert get('/api/documents/EFTA01288148')['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1]
    assert get('/api/emails?document=EFTA01262791')['total_groups']==0
    assert get('/api/search?q=EFTA01285837&date_from=2015-11-01&date_to=2015-11-30')['total_documents']==0
    indictment=get('/api/documents/EFTA00009747?page=20')
    assert indictment['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[20]
    assert indictment['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert indictment['date_review']['primary_date']=='2019-11-19'
    assert indictment['date_review']['date_type']=='court_filing'
    assert get('/api/search?q=EFTA00009747&date_from=2019-11-19&date_to=2019-11-19')['total_documents']==1
    assert get('/api/search?q=EFTA00009747&date_from=2019-08-10&date_to=2019-08-10')['total_documents']==0
    assert get('/api/documents/EFTA00027884')['date_review']['primary_date']=='2019-12-11'
    assert get('/api/documents/EFTA00027884')['date_review']['date_type']=='transcript_session'
    assert get('/api/documents/EFTA00019484')['date_review']['primary_date']=='2021-03-24'
    assert get('/api/search?q=EFTA00019484&date_from=2021-03-29&date_to=2021-03-29')['total_documents']==0
    assert get('/api/documents/EFTA00033965')['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA00033965&date_from=2019-07-08&date_to=2019-07-10')['total_documents']==0
    assert get('/api/documents/EFTA00039022')['date_review']['status']=='uncertain'
    assert get('/api/emails?document=EFTA00019484')['total_groups']==7
    assert get('/api/emails?document=EFTA00039022')['total_groups']==0
    assert get('/api/search?q=EFTA00039022&date_from=2023-10-10&date_to=2023-10-10')['total_documents']==0
    letter=get('/api/documents/EFTA00065579?page=2')
    assert letter['date_review']['primary_date']=='2020-12-01'
    assert letter['date_review']['date_type']=='letter'
    assert letter['date_review']['evidence_quote']=='December C 2020'
    assert letter['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[2]
    assert letter['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert get('/api/emails?document=EFTA00077515&filter=boundary')['total_groups']==2
    assert get('/api/search?q=EFTA00082124&date_from=2019-08-14&date_to=2019-08-14')['total_documents']==1
    assert get('/api/search?q=EFTA00082124&date_from=2019-08-19&date_to=2019-08-19')['total_documents']==0
    assert get('/api/search?q=EFTA00077515&date_from=2019-08-18&date_to=2019-08-18')['total_documents']==0
    assert get('/api/documents/EFTA00039156')['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA00039156&date_from=2013-12-06&date_to=2013-12-06')['total_documents']==0
    assert get('/api/search?q=EFTA00065579&date_from=2020-12-01&date_to=2020-12-01')['total_documents']==1
    wave10=get('/api/documents/EFTA00008489')
    assert wave10['date_review']['status']=='uncertain'
    assert wave10['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1]
    assert wave10['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert 'custody' in ' '.join(wave10['source_quality_review']['ocr_assessment']['notes']).lower()
    assert get('/api/emails?document=EFTA00008489')['total_groups']==0
    assert get('/api/search?q=EFTA00008489&date_from=2009-10-28&date_to=2009-10-28')['total_documents']==0
    assert get('/api/documents/EFTA00008528')['date_review']['status']=='uncertain'
    communication=get('/api/documents/EFTA00005707')
    assert communication['date_review']['primary_date']=='2011-03-14' and communication['date_review']['date_type']=='communication'
    assert get('/api/search?q=EFTA00005707&date_from=2011-03-21&date_to=2011-03-21')['total_documents']==0
    wave9 = get('/api/documents/EFTA00007501')
    assert wave9['date_review']['status']=='uncertain'
    assert wave9['source_quality_review']['ocr_assessment']['inspected_pdf_pages']==[1]
    assert wave9['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert 'Aug 20, 2006' in wave9['page']['text']
    assert get('/api/emails?document=EFTA00005707')['total_groups']==0
    matches = get('/api/search?q=grand%20jury&dataset=6')
    assert matches['total_documents'] == 11 and matches['total_matching_pages'] == 97
    page = get('/api/documents/EFTA00008529?page=2')
    assert page['page']['number'] == 2 and page['page']['text']
    assert get('/api/search?quality=review')['total_documents'] == 110
    assert get('/api/search?q=zzznomatchpilot')['total_documents'] == 0
    assert overview['date_status_counts']=={'dated':131,'uncertain':134}
    assert overview['date_status_counts'].get('unreviewed',0)==0
    words=get('/api/words')
    assert (words['eligible_dated_documents'],words['excluded_without_reviewed_date'])==(131,134)
    reporting=get('/api/words?date_basis=reporting_period')
    assert (reporting['eligible_reporting_period_documents'],reporting['excluded_without_reviewed_period'],reporting['selected_documents'])==(12,253,12)
    assert reporting['period_scope']==dict(reviewed_page_documents=11,whole_document_fallback_documents=1)
    selected=get('/api/words?date_basis=reporting_period&date_from=2015-11-30&date_to=2015-11-30')
    assert (selected['selected_documents'],selected['selected_pages'])==(4,17)
    assert selected['period_scope']==dict(reviewed_page_documents=4,whole_document_fallback_documents=0)
    assert {s['file_id'] for term in selected['terms'] for s in term['sources']}=={'EFTA01280951','EFTA01285837','EFTA01285834','EFTA01291697'}
    assert get('/api/words?date_basis=reporting_period&date_from=2015-12-01&date_to=2015-12-01')['selected_documents']==1
    assert get('/api/documents/EFTA00039826')['date_review']['date_type']=='letter'
    assert get('/api/documents/EFTA00008892')['date_review']['date_type']=='presentation'
    assert get('/api/documents/EFTA02212924')['date_review']['primary_date'] is None
    assert get('/api/documents/EFTA00018844')['date_review']['date_type']=='court_order'
    assert get('/api/documents/EFTA00034623')['date_review']['primary_date']=='2019-07-24'
    assert get('/api/documents/EFTA00009713')['date_review']['status']=='uncertain'
    memo=get('/api/search?q=EFTA00034623&date_from=2019-07-23&date_to=2019-07-23')
    assert memo['total_documents']==0
    timeline=get('/api/timeframes')
    assert (timeline['selected_documents'],timeline['prepared_briefs'],timeline['date_evidence_only'],timeline['source_checked_briefs'])==(131,36,95,36)
    assert get('/api/timeframes?date_from=2017-05-23&date_to=2017-05-23')['selected_documents']==0
    dated=get('/api/search?date_from=2019-06-18&date_to=2019-06-18')
    assert dated['total_documents']==3 and {r['id'] for r in dated['results']}=={'EFTA00008529','EFTA00008599','EFTA01264396'}
    assert get('/api/search?date_status=uncertain')['total_documents']==134
    assert get('/api/search?date_status=undated')['total_documents']==0
    assert get('/api/search?date_status=unreviewed')['total_documents']==0
    assert get('/api/search?date_from=2014-01-01&date_to=2014-01-01&q=EFTA02730265')['total_documents']==0
    assert get('/api/documents/EFTA00039806')['date_review']['evidence_page']==2
    people=get('/api/people')['people']
    snapshot=json.loads((Path(__file__).resolve().parents[1]/'data/pilot/2026-11-01/people-coverage.json').read_text(encoding='utf-8'))
    assert len(people)==len(snapshot['people'])==22
    fields=('id','label','documents','pages','occurrences')
    assert {p['id'] for p in people}=={p['id'] for p in snapshot['people']}
    for old in snapshot['people']:
        current=next(p for p in people if p['id']==old['id'])
        assert all(current[k]>=old[k] for k in ('documents','pages','occurrences'))
    names={p['id']:p for p in people}
    assert names['ghislaine-maxwell']['documents']==30 and names['ghislaine-maxwell']['pages']==124
    person=get('/api/search?person=ghislaine-maxwell&date_from=2020-06-29&date_to=2020-06-29')
    assert person['total_documents']==4 and {r['id'] for r in person['results']}=={'EFTA00008631','EFTA00008716','EFTA00008892','EFTA00008920'}
    assert person['results'][0]['matching_pages'][0]==1
    page=get('/api/documents/EFTA00008631?page=1')
    assert any(m['id']=='ghislaine-maxwell' for m in page['page']['name_mentions'])
    assert get('/api/search?person=ghislaine-maxwell&dataset=1')['total_documents']==0
    expanded=get('/api/search?person=alan-dershowitz')
    assert expanded['total_documents']==1 and expanded['results'][0]['first_page']==14
    assert expanded['results'][0]['matching_pages']==[14]
    assert get('/api/search?person=ken-starr')['total_documents']==4
    email_metadata=json.loads((Path(__file__).resolve().parents[1]/'data/pilot/2026-11-01/email-summary.json').read_text(encoding='utf-8'))
    email_review=get('/api/emails')
    assert email_review['summary']['candidate_occurrences']==275
    assert email_review['summary']['source_review']['reviewed_candidates']==201
    assert email_review['summary']['unique_messages'] is None
    assert get('/api/emails?filter=repeats')['total_groups']==2
    inline=get('/api/emails?document=EFTA02212905')
    assert inline['total_groups']==1
    assert 'date_missing' in inline['results'][0]['representative']['flags']
    assert inline['results'][0]['representative']['parsed_timestamp_candidate'] is None
    assert 'May 18, 2017' in inline['results'][0]['representative']['body']
    added=get('/api/documents/EFTA00032045?page=1')
    assert added['date_review']['primary_date']=='2020-07-06' and added['page']['text'].startswith('Front ')
    new_email=get('/api/emails?document=EFTA00032045')['results'][0]['representative']
    assert new_email['derived_text_layer']['kind']=='reviewed_header_labels_v1'
    assert new_email['native_header_evidence'][0]['text']=='Front '
    assert '\n'.join(s['text'] for s in new_email['body_partition']['spans'])==new_email['body']
    assert get('/api/documents/EFTA00075976')['date_review']['evidence_page']==3
    assert get('/api/documents/EFTA00059374')['date_review']['primary_date']=='2019-08-10'
    assert get('/api/documents/EFTA00078194')['date_review']['status']=='uncertain'
    assert get('/api/documents/EFTA00039153')['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA00078194&date_from=2020-10-23&date_to=2020-10-23')['total_documents']==0
    assert get('/api/search?q=EFTA00073640&date_from=2021-11-30&date_to=2021-11-30')['total_documents']==0
    assert get('/api/search?q=EFTA00073640&date_from=2021-12-01&date_to=2021-12-01')['total_documents']==1
    assert get('/api/documents/EFTA01262784')['date_review']['primary_date']=='2019-06-27'
    period=get('/api/search?period_from=2015-11-30&period_to=2015-11-30')
    assert {r['id'] for r in period['results']}=={'EFTA01280951','EFTA01285837','EFTA01285834','EFTA01291697'}
    assert get('/api/search?period_from=2015-12-01&period_to=2015-12-01')['total_documents']==1
    assert get('/api/search?period_from=2015-11-01&date_status=uncertain')['total_documents']==11
    assert get('/api/search?period_from=2015-11-01&date_status=dated')['total_documents']==0
    layout=get('/api/documents/EFTA01280951?page=2')
    assert layout['source_quality_review']['layout_status']=='multiple_date_amount_columns_flattened'
    assert layout['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA01280951&date_from=2015-11-01&date_to=2015-11-30')['total_documents']==0
    assert get('/api/documents/EFTA01281641')['source_quality_review']['layout_status']=='handwriting_ocr_inadequate_separate_editorial_layer'
    assert get('/api/emails?document=EFTA01283668')['total_groups']==0
    wave=get('/api/emails?document=EFTA00073640')['results']
    assert any(r['representative']['source_review']['header_status']=='source_order_mismatch' for r in wave)
    assert get('/api/documents/EFTA00064578?page=6')['date_review']['primary_date']=='2022-03-10'
    assert get('/api/emails')['summary']['body_partitions']['annotated_candidates']==130
    mismatch=get('/api/emails?document=EFTA02215291&filter=boundary')['results'][0]['representative']
    assert mismatch['source_review']['boundary_status']=='source_order_mismatch' and not mismatch.get('body_partition')
    assert get('/api/emails?document=EFTA02216544')['results'][0]['representative']['source_review']['boundary_status']=='calendar_alert_not_correspondence'
    assert get('/api/documents/EFTA02215926?page=3')['date_review']['primary_date']=='2017-06-14'
    assert get('/api/documents/EFTA02213471')['date_review']['primary_date']=='2017-05-19'
    assert get('/api/documents/EFTA02213987')['date_review']['status']=='uncertain'
    assert get('/api/documents/EFTA02216544')['date_review']['primary_date'] is None
    assert get('/api/search?q=EFTA02215291&date_from=2017-06-15&date_to=2017-06-15')['total_documents']==0
    assert get('/api/timeframes?dataset=11&date_from=2017-05-01&date_to=2017-07-31')['date_evidence_only']==18
    compound=get('/api/documents/EFTA02857524?page=80')['source_quality_review']['component_assessment']
    assert not compound['whole_document_review'] and len(compound['visually_inspected_pdf_pages'])==14
    assert get('/api/documents/EFTA02731708')['page']['text'].strip()=='EFTA02731708'
    assert get('/api/documents/EFTA02731593')['date_review']['primary_date']=='2023-06-22'
    assert get('/api/documents/EFTA02857524')['date_review']['status']=='uncertain'
    assert get('/api/documents/EFTA02731708')['date_review']['primary_date'] is None
    assert get('/api/search?q=EFTA02731593&date_from=2023-06-21&date_to=2023-06-21')['total_documents']==0
    photo=get('/api/documents/EFTA00000002')
    assert photo['page']['text'].strip()=='EFTA00000002' and photo['date_review']['status']=='uncertain'
    log=get('/api/documents/EFTA00003158')
    assert 'three local Windows OCR passes' in log['source_quality_review']['notes']
    assert 'sample_log_row_literal' not in json.dumps(log) and 'literal_reading' not in json.dumps(log)
    assert get('/api/emails?document=EFTA00003158')['total_groups']==0
    assert log['date_review']['status']=='uncertain' and log['date_review']['primary_date'] is None
    assert get('/api/search?q=EFTA00003158&date_from=2019-08-12&date_to=2019-08-12')['total_documents']==0
    added=get('/api/documents/EFTA00003601?page=2')
    assert added['page_count']==2 and added['page']['number']==2 and added['date_review']['status']=='uncertain'
    assert 'Partial camera overlay' in get('/api/documents/EFTA00003726')['source_quality_review']['notes']
    assert get('/api/emails?document=EFTA00003601')['total_groups']==0
    overlay=get('/api/documents/EFTA00003726')['date_review']
    assert overlay['status']=='uncertain' and overlay['primary_date'] is None
    assert added['date_review']['inspected_pdf_pages']==[1,2]
    assert get('/api/search?q=EFTA00003726&date_from=2020-01-01&date_to=2025-12-31')['total_documents']==0
    receipt=get('/api/documents/EFTA00004231')
    assert receipt['date_review']['status']=='dated'
    assert receipt['source_quality_review']['ocr_assessment']['native_replacement_accepted'] is False
    assert get('/api/documents/EFTA00005586?page=119')['page']['number']==119
    assert get('/api/emails?document=EFTA00004577')['total_groups']==0
    assert 'literal_reading' not in json.dumps(receipt)
    assert receipt['date_review']['primary_date']=='2020-07-17' and receipt['date_review']['date_type']=='evidence_received'
    assert get('/api/documents/EFTA00005586')['date_review']['status']=='uncertain'
    assert get('/api/search?q=EFTA00003931&date_from=2020-07-27&date_to=2020-07-27')['total_documents']==0
    assert get('/api/timeframes?dataset=3&date_from=2020-07-17&date_to=2020-07-17')['date_evidence_only']==1
    for path, status in [('/api/documents/EFTA00008529?page=0',400),('/README.md',404),('/pdf/../../README.md',404),('/api/words?date_basis=unknown',400),('/api/search?date_from=2021-02-29',400),('/api/search?period_from=2021-02-29',400),('/api/search?period_from=2021-01-01&period_to=2020-01-01',400),('/api/search?date_from=2020-01-01&date_to=2019-01-01',400),('/api/search?person=unknown',400),('/api/emails?filter=invented',400),('/api/emails?document=../../README.md',400),('/api/emails?page=0',400)]:
        try: get(path)
        except HTTPError as exc: assert exc.code == status, (path,exc.code)
        else: raise AssertionError(f'Expected HTTP {status} for {path}')
    for source_id in ('EFTA00008529','EFTA00032045'):
        with urlopen(Request(BASE + '/pdf/'+source_id,headers={'Range':'bytes=0-7'}),timeout=10) as response:
            body = response.read()
            assert response.status == 206 and len(body) == 8 and body.startswith(b'%PDF-')
    print('HTTP smoke passed: coverage, search, person/date filters, email review, page evidence, input errors, file-route isolation, and PDF byte ranges.')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',default=BASE)
    BASE=parser.parse_args().base_url.rstrip('/')
    main()
