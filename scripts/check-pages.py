"""Write local Python API reference responses for the static-adapter tests."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'viewer'))
from server import Catalog

catalog=Catalog()
paths=['/api/overview','/api/people','/api/documents/EFTA00039806?page=2','/api/emails?document=EFTA02212905','/api/emails?filter=repeats','/api/emails?filter=reviewed','/api/emails?filter=boundary',
 '/api/search','/api/search?q=grand%20jury&dataset=6','/api/search?person=ghislaine-maxwell&date_from=2020-06-29&date_to=2020-06-29',
 '/api/search?q=EFTA00008529','/api/search?q=Epstein&quality=review','/api/search?q=SDNY_GM','/api/search?date_status=unreviewed','/api/search?person=alan-dershowitz']
rows=[]
paths+=['/api/documents/EFTA02730271?page=3','/api/documents/EFTA02731484','/api/documents/EFTA02731630?page=2','/api/documents/EFTA02731729?page=3','/api/documents/EFTA02858495?page=2','/api/emails?document=EFTA02731484','/api/emails?document=EFTA02731630','/api/emails?document=EFTA02731729','/api/emails?document=EFTA02858495','/api/search?dataset=12&date_status=unreviewed','/api/search?q=EFTA02731484&date_from=2023-07-21&date_to=2023-07-21','/api/search?q=EFTA02858495&date_from=2019-10-16&date_to=2019-10-16']
paths+=['/api/search?q=EFTA02212885&date_from=2017-04-24&date_to=2017-04-24','/api/search?q=EFTA02212885&date_from=2017-04-27&date_to=2017-04-27','/api/search?q=EFTA02214101&date_from=2017-05-22&date_to=2017-05-22','/api/search?q=EFTA02214101&date_from=2017-05-21&date_to=2017-05-21','/api/search?q=EFTA02215611&date_from=2017-06-21&date_to=2017-06-21','/api/search?q=EFTA02217061&date_from=2017-06-16&date_to=2017-06-16','/api/search?q=EFTA02217061&date_from=2017-06-15&date_to=2017-06-15','/api/search?q=EFTA02217061&date_from=2017-06-20&date_to=2017-06-20','/api/search?dataset=11&date_status=uncertain','/api/words?date_from=2017-05-22&date_to=2017-05-22','/api/timeframes?date_from=2017-06-21&date_to=2017-06-21']
paths+=['/api/documents/EFTA02212885?page=4','/api/documents/EFTA02214101','/api/documents/EFTA02215611','/api/documents/EFTA02217061?page=2','/api/documents/EFTA02218279','/api/emails?document=EFTA02212885','/api/emails?document=EFTA02214101','/api/emails?document=EFTA02215611','/api/emails?document=EFTA02217061','/api/emails?document=EFTA02218279','/api/search?q=EFTA02218279&date_from=2017-08-14&date_to=2017-08-14','/api/search?dataset=11&date_status=unreviewed']
paths+=['/api/search?q=EFTA01262791&date_from=2020-01-02&date_to=2020-01-02','/api/search?q=EFTA01285837&period_from=2015-11-30&period_to=2015-11-30','/api/search?q=EFTA01285837&period_from=2015-12-01&period_to=2015-12-01','/api/search?q=EFTA01288148&period_from=2018-12-31&period_to=2018-12-31','/api/search?q=EFTA01288148&period_from=2019-01-01&period_to=2019-01-01','/api/search?dataset=10&date_status=uncertain','/api/words?date_basis=reporting_period&date_from=2018-12-31&date_to=2018-12-31']
paths+=['/api/documents/EFTA01262791?page=7','/api/documents/EFTA01280448?page=2','/api/documents/EFTA01282042','/api/documents/EFTA01285837?page=2','/api/documents/EFTA01288148','/api/emails?document=EFTA01262791','/api/search?q=EFTA01285837&date_from=2015-11-01&date_to=2015-11-30','/api/search?q=EFTA01282042&date_status=unreviewed']
paths+=['/api/search?q=EFTA00009747&date_from=2019-11-19&date_to=2019-11-19','/api/search?q=EFTA00009747&date_from=2019-08-10&date_to=2019-08-10','/api/search?q=EFTA00019484&date_from=2021-03-24&date_to=2021-03-24','/api/search?q=EFTA00019484&date_from=2021-03-29&date_to=2021-03-29','/api/search?q=EFTA00027884&date_from=2019-12-11&date_to=2019-12-11','/api/search?q=EFTA00033965&date_from=2019-07-08&date_to=2019-07-10','/api/search?q=EFTA00039022&date_from=2024-07-17&date_to=2024-07-17','/api/timeframes?date_from=2019-11-19&date_to=2019-11-19','/api/words?date_from=2021-03-24&date_to=2021-03-24','/api/search?dataset=8&date_status=uncertain']
paths+=['/api/documents/EFTA00009747?page=20','/api/documents/EFTA00019484?page=2','/api/documents/EFTA00027884?page=14','/api/documents/EFTA00033965','/api/documents/EFTA00039022','/api/emails?document=EFTA00019484','/api/emails?document=EFTA00039022','/api/search?q=EFTA00019484&date_status=unreviewed','/api/search?q=EFTA00039022&date_from=2023-10-10&date_to=2023-10-10']
paths+=['/api/search?q=EFTA00039156&date_from=2013-12-06&date_to=2013-12-06','/api/search?q=EFTA00039156&date_status=uncertain','/api/search?q=EFTA00065579&date_from=2020-12-01&date_to=2020-12-01','/api/search?q=EFTA00077515&date_from=2019-08-18&date_to=2019-08-18','/api/search?q=EFTA00082124&date_from=2019-08-19&date_to=2019-08-19','/api/timeframes?date_from=2020-12-01&date_to=2020-12-01','/api/words?date_from=2020-12-01&date_to=2020-12-01']
paths+=['/api/documents/EFTA00039156?page=34','/api/documents/EFTA00065579?page=2','/api/documents/EFTA00072576','/api/documents/EFTA00077515?page=3','/api/documents/EFTA00082124?page=4','/api/emails?document=EFTA00072576','/api/emails?document=EFTA00077515','/api/emails?document=EFTA00082124','/api/search?q=EFTA00082124&date_status=unreviewed','/api/search?q=EFTA00082124&date_from=2019-08-14&date_to=2019-08-14']
paths+=['/api/search?dataset=5&date_status=uncertain','/api/search?q=EFTA00008489&date_from=2009-10-28&date_to=2009-10-28','/api/search?q=EFTA00008489&date_from=2001-08-17&date_to=2001-08-17','/api/search?q=EFTA00008528&date_status=uncertain']
paths+=['/api/documents/EFTA00008489','/api/documents/EFTA00008501','/api/documents/EFTA00008528','/api/search?dataset=5&date_status=unreviewed','/api/emails?document=EFTA00008489']
paths+=['/api/documents/EFTA00005707','/api/search?q=EFTA00005707&date_from=2011-03-14&date_to=2011-03-14','/api/search?q=EFTA00005707&date_from=2011-03-21&date_to=2011-03-21','/api/timeframes?dataset=4&date_from=2011-03-14&date_to=2011-03-14','/api/search?q=EFTA00007501&date_status=uncertain']
paths+=['/api/documents/EFTA00007501','/api/documents/EFTA00007684','/api/documents/EFTA00007968?page=2','/api/search?dataset=4&date_status=unreviewed','/api/emails?document=EFTA00005707']
paths+=['/api/coverage','/api/emails?filter=unreviewed','/api/emails?filter=sender','/api/emails?filter=recipient','/api/emails?filter=date']
paths+=['/api/words','/api/words?date_from=2020-01-01&date_to=2020-12-31','/api/words?dataset=6','/api/words?person=ghislaine-maxwell','/api/words?exclude=epstein%2Ccourt','/api/words?date_from=1900-01-01&date_to=1900-01-02']
paths+=['/api/words?date_from=2018-10-10&date_to=2018-10-10&dataset=10','/api/search?date_status=uncertain&q=EFTA02212924','/api/documents/EFTA02730477?page=1']
paths+=['/api/timeframes','/api/timeframes?date_from=2021-04-01&date_to=2021-04-30','/api/timeframes?dataset=6','/api/timeframes?person=ghislaine-maxwell','/api/timeframes?date_from=1900-01-01&date_to=1900-01-02','/api/timeframes?date_from=2017-05-23&date_to=2017-05-23']
paths+=['/api/documents/EFTA00032045?page=1','/api/documents/EFTA00039023?page=2','/api/emails?document=EFTA00014597','/api/emails?document=EFTA00021826','/api/emails?document=EFTA00032045','/api/search?q=EFTA00009713&date_status=uncertain']
paths+=['/api/documents/EFTA00018844','/api/timeframes?date_from=2019-07-24&date_to=2019-07-24','/api/words?date_from=2023-06-28&date_to=2023-06-28']
paths+=['/api/documents/EFTA00064578?page=6','/api/emails?document=EFTA00073640','/api/emails?document=EFTA00079911&page=2','/api/emails?document=EFTA00082128','/api/search?q=EFTA00075976&date_status=dated','/api/search?dataset=9&quality=review']
paths+=['/api/documents/EFTA00078194','/api/documents/EFTA00075976?page=3','/api/timeframes?date_from=2021-12-01&date_to=2021-12-01','/api/words?date_from=2008-06-18&date_to=2008-06-18','/api/search?q=EFTA00078194&date_from=2020-10-23&date_to=2020-10-23']
paths+=['/api/documents/EFTA01280951?page=2','/api/documents/EFTA01281641?page=2','/api/documents/EFTA01283668?page=3','/api/search?q=EFTA01280951&date_from=2015-11-01&date_to=2015-11-30','/api/emails?document=EFTA01283668','/api/search?dataset=10']
paths+=['/api/search?period_from=2015-11-30&period_to=2015-11-30','/api/search?period_from=2015-12-01&period_to=2015-12-01','/api/search?period_from=2015-11-01&date_status=uncertain','/api/search?period_to=2014-08-01','/api/search?period_from=2018-06-30&dataset=10&person=jeffrey-epstein','/api/search?period_from=2015-11-01&date_status=dated','/api/documents/EFTA01262784?page=7']
paths+=['/api/words?date_basis=reporting_period','/api/words?date_basis=reporting_period&date_from=2015-11-30&date_to=2015-11-30','/api/words?date_basis=reporting_period&date_from=2015-12-01&date_to=2015-12-01','/api/words?date_basis=reporting_period&dataset=1','/api/words?date_basis=reporting_period&person=jeffrey-epstein&exclude=bank%2Cbalance','/api/words?date_basis=reporting_period&date_to=2014-08-01']
paths+=['/api/search?dataset=11','/api/emails?document=EFTA02215291&filter=boundary','/api/emails?document=EFTA02217241&filter=boundary','/api/emails?document=EFTA02216544','/api/documents/EFTA02215926?page=3']
paths+=['/api/documents/EFTA02213471','/api/search?q=EFTA02213987&date_status=uncertain','/api/search?q=EFTA02215291&date_from=2017-06-15&date_to=2017-06-15','/api/timeframes?dataset=11&date_from=2017-05-01&date_to=2017-07-31','/api/words?dataset=11&date_from=2017-05-19&date_to=2017-05-19']
paths+=['/api/documents/EFTA02857524?page=80','/api/documents/EFTA02731708','/api/emails?document=EFTA02731593&filter=boundary','/api/emails?document=EFTA02731511','/api/search?dataset=12&date_status=unreviewed']
paths+=['/api/documents/EFTA02731593','/api/search?q=EFTA02857524&date_status=uncertain','/api/search?q=EFTA02731593&date_from=2023-06-21&date_to=2023-06-21','/api/timeframes?dataset=12&date_from=2023-06-22&date_to=2023-06-22','/api/words?dataset=12&date_from=2023-06-22&date_to=2023-06-22']
paths+=['/api/documents/EFTA00000002','/api/documents/EFTA00003158','/api/emails?document=EFTA00003158','/api/search?dataset=1&quality=review','/api/search?q=EFTA00003158&date_status=unreviewed']
paths+=['/api/search?q=EFTA00003158&date_status=uncertain','/api/search?q=EFTA00000002&date_status=uncertain','/api/search?q=EFTA00003158&date_from=2019-08-12&date_to=2019-08-12']
paths+=['/api/documents/EFTA00003601?page=2','/api/documents/EFTA00003726','/api/documents/EFTA00003792','/api/emails?document=EFTA00003601','/api/search?dataset=2&date_status=unreviewed']
paths+=['/api/search?q=EFTA00003726&date_status=uncertain','/api/search?q=EFTA00003601&date_status=uncertain','/api/search?q=EFTA00003726&date_from=2020-01-01&date_to=2025-12-31']
paths+=['/api/documents/EFTA00004231','/api/documents/EFTA00003858?page=4','/api/documents/EFTA00005586?page=119','/api/documents/EFTA00004577?page=43','/api/search?dataset=3&date_status=unreviewed','/api/emails?document=EFTA00004577']
paths+=['/api/search?q=EFTA00004231&date_from=2020-07-17&date_to=2020-07-17','/api/search?q=EFTA00003931&date_from=2020-07-27&date_to=2020-07-27','/api/timeframes?dataset=3&date_from=2020-07-17&date_to=2020-07-17','/api/words?dataset=3&date_from=2020-07-17&date_to=2020-07-17','/api/search?q=EFTA00005091&date_status=uncertain']
for path in paths:
    url=urlsplit(path);q={k:v[0] for k,v in parse_qs(url.query).items()}
    if url.path=='/api/overview':result=catalog.overview()
    elif url.path=='/api/coverage':result=catalog.coverage()
    elif url.path=='/api/words':result=catalog.words(**q)
    elif url.path=='/api/timeframes':result=catalog.timeframes(**q)
    elif url.path=='/api/people':result=catalog.people()
    elif url.path.startswith('/api/documents/'):result=catalog.document(url.path.rsplit('/',1)[-1],q.get('page',1))
    elif url.path=='/api/emails':result=catalog.emails(q.get('filter','all'),q.get('document',''),q.get('page',1))
    else:result=catalog.search(**q)
    rows.append({'path':path,'result':result})
(ROOT/'tmp').mkdir(exist_ok=True)
(ROOT/'tmp/pages-golden.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
print(f'Prepared {len(rows)} reference responses.')
