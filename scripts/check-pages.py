"""Write local Python API reference responses for the static-adapter tests."""
import json
import sys
from datetime import date,timedelta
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
paths+=['/api/search?q=EFTA02218281&date_from=2017-08-04&date_to=2017-08-04','/api/search?q=EFTA02218452&date_from=2017-08-11&date_to=2017-08-11','/api/search?q=EFTA02218452&date_from=2017-08-12&date_to=2017-08-12','/api/search?q=EFTA02218452&date_from=2017-08-13&date_to=2017-08-13','/api/search?q=EFTA02218620&date_from=2017-07-09&date_to=2017-07-09','/api/search?q=EFTA02218785&date_from=2017-08-17&date_to=2017-08-17','/api/search?q=EFTA02218986&date_from=2017-06-26&date_to=2017-06-26','/api/search?q=EFTA02218986&date_from=2017-07-03&date_to=2017-07-03','/api/words?date_from=2017-07-06&date_to=2017-07-06','/api/timeframes?date_from=2017-08-11&date_to=2017-08-11']
paths+=['/api/documents/EFTA02218281','/api/documents/EFTA02218452?page=3','/api/documents/EFTA02218620?page=3','/api/documents/EFTA02218785?page=2','/api/documents/EFTA02218986','/api/emails?document=EFTA02218281','/api/emails?document=EFTA02218452','/api/emails?document=EFTA02218620','/api/emails?document=EFTA02218785','/api/emails?document=EFTA02218986','/api/search?dataset=11&date_status=unreviewed','/api/search?q=EFTA02218620&date_from=2017-07-06&date_to=2017-07-06']
paths+=['/api/search?q=EFTA02731632&date_from=2023-08-02&date_to=2023-08-02','/api/search?q=EFTA02731632&date_from=2023-08-01&date_to=2023-08-01','/api/search?q=EFTA02731732&date_from=2024-03-06&date_to=2024-03-06','/api/search?q=EFTA02731732&date_from=2024-03-05&date_to=2024-03-05','/api/search?q=EFTA02858491&date_from=2019-08-20&date_to=2019-08-20','/api/search?q=EFTA02858491&date_from=2019-08-21&date_to=2019-08-21','/api/words?date_from=2023-08-02&date_to=2023-08-02','/api/timeframes?date_from=2019-08-30&date_to=2019-08-30','/api/words?date_from=2024-03-06&date_to=2024-03-06','/api/search?dataset=12&date_status=uncertain']
paths+=['/api/documents/EFTA02730274?page=194','/api/documents/EFTA02731486?page=2','/api/documents/EFTA02731632','/api/documents/EFTA02731732','/api/documents/EFTA02858491?page=4','/api/emails?document=EFTA02731486','/api/emails?document=EFTA02731632','/api/emails?document=EFTA02731732','/api/search?dataset=12&date_status=unreviewed','/api/search?q=EFTA02731486&date_from=2023-05-30&date_to=2023-05-30','/api/search?q=EFTA02858491&date_from=2019-08-30&date_to=2019-08-30','/api/search?q=EFTA02730274&date_from=2025-03-12&date_to=2025-03-12']
paths+=['/api/search?q=EFTA01262798&date_from=2020-01-07&date_to=2020-01-07','/api/search?q=EFTA01282041&date_from=2019-04-19&date_to=2019-04-19','/api/search?q=EFTA01285834&period_from=2015-11-30&period_to=2015-11-30','/api/search?q=EFTA01285834&period_from=2015-12-01&period_to=2015-12-01','/api/search?q=EFTA01288145&period_from=2018-12-31&period_to=2018-12-31','/api/search?q=EFTA01288145&period_from=2019-01-01&period_to=2019-01-01','/api/words?date_from=2019-07-11&date_to=2019-07-11','/api/timeframes?date_from=2019-07-11&date_to=2019-07-11','/api/documents/EFTA01262798?page=4','/api/search?dataset=10&date_status=uncertain']
paths+=['/api/documents/EFTA01262798?page=7','/api/documents/EFTA01280446?page=2','/api/documents/EFTA01282041','/api/documents/EFTA01285834?page=3','/api/documents/EFTA01288145?page=2','/api/emails?document=EFTA01262798','/api/emails?document=EFTA01282041','/api/search?dataset=10&date_status=unreviewed','/api/search?q=EFTA01262798&date_from=2020-01-08&date_to=2020-01-08','/api/search?q=EFTA01282041&date_from=2019-07-11&date_to=2019-07-11','/api/search?q=EFTA01285834&date_from=2015-11-30&date_to=2015-11-30','/api/search?q=EFTA01288145&date_from=2018-12-31&date_to=2018-12-31']
paths+=['/api/search?q=EFTA00009767&date_from=2019-08-09&date_to=2019-08-09','/api/search?q=EFTA00019486&date_from=2021-03-24&date_to=2021-03-24','/api/search?q=EFTA00019486&date_from=2021-03-08&date_to=2021-03-08','/api/search?q=EFTA00027912&date_from=2019-12-10&date_to=2019-12-10','/api/search?q=EFTA00027912&date_from=2019-12-09&date_to=2019-12-09','/api/search?q=EFTA00027912&date_from=2019-01-10&date_to=2019-01-10','/api/search?q=EFTA00039021&date_from=2023-10-10&date_to=2023-10-10','/api/search?q=EFTA00033966&date_from=2019-07-08&date_to=2019-07-08','/api/words?date_from=2023-10-10&date_to=2023-10-10','/api/timeframes?date_from=2019-12-10&date_to=2019-12-10']
paths+=['/api/documents/EFTA00009767?page=8','/api/documents/EFTA00019486','/api/documents/EFTA00027912?page=4','/api/documents/EFTA00033966?page=13','/api/documents/EFTA00039021','/api/emails?document=EFTA00019486','/api/emails?document=EFTA00027912','/api/emails?document=EFTA00039021','/api/search?dataset=8&date_status=unreviewed','/api/search?q=EFTA00019486&date_from=2021-03-25&date_to=2021-03-25']
paths+=['/api/search?q=EFTA00039190&date_from=2016-11-23&date_to=2016-11-23','/api/search?q=EFTA00039190&date_from=2011-07-29&date_to=2011-07-29','/api/search?q=EFTA00072577&date_from=2019-10-09&date_to=2019-10-09','/api/search?q=EFTA00072577&date_from=2019-10-08&date_to=2019-10-08','/api/search?q=EFTA00072577&date_from=2019-07-08&date_to=2019-07-08','/api/search?q=EFTA00077539&date_from=2019-09-10&date_to=2019-09-10','/api/search?q=EFTA00077539&date_from=2019-01-01&date_to=2019-01-01','/api/search?q=EFTA00082123&date_from=2019-08-13&date_to=2019-08-13','/api/words?date_from=2016-11-23&date_to=2016-11-23','/api/timeframes?date_from=2020-12-07&date_to=2020-12-07']
paths+=['/api/documents/EFTA00039190?page=18','/api/documents/EFTA00065581?page=2','/api/documents/EFTA00072577','/api/documents/EFTA00077539?page=4','/api/documents/EFTA00082123','/api/emails?document=EFTA00072577','/api/emails?document=EFTA00082123','/api/emails?document=EFTA00077539','/api/search?dataset=9&date_status=unreviewed','/api/search?q=EFTA00065581&date_from=2020-12-07&date_to=2020-12-07','/api/search?q=EFTA00077539&date_from=2019-08-20&date_to=2019-08-20']
paths+=['/api/search?q=EFTA02212889&date_from=2017-05-18&date_to=2017-05-18','/api/search?q=EFTA02212889&date_from=2017-05-19&date_to=2017-05-19','/api/search?q=EFTA02214100&date_from=2017-05-29&date_to=2017-05-29','/api/search?q=EFTA02214100&date_from=2016-03-11&date_to=2016-03-11','/api/search?q=EFTA02215608&date_from=2017-06-13&date_to=2017-06-13','/api/search?q=EFTA02215608&date_from=2017-06-05&date_to=2017-06-05','/api/search?q=EFTA02217059&date_from=2017-06-20&date_to=2017-06-20','/api/search?q=EFTA02217059&date_from=2017-07-01&date_to=2017-07-02','/api/search?q=EFTA02218277&date_from=2017-07-05&date_to=2017-07-05','/api/search?q=EFTA02218277&date_from=2017-05-07&date_to=2017-05-07','/api/words?date_from=2017-07-05&date_to=2017-07-05','/api/timeframes?date_from=2017-05-18&date_to=2017-05-18']
paths+=['/api/documents/EFTA02212889','/api/documents/EFTA02214100','/api/documents/EFTA02215608?page=3','/api/documents/EFTA02217059?page=2','/api/documents/EFTA02218277?page=2','/api/emails?document=EFTA02212889','/api/emails?document=EFTA02214100','/api/emails?document=EFTA02215608','/api/emails?document=EFTA02217059','/api/emails?document=EFTA02218277','/api/search?q=EFTA02215608&date_from=2017-06-08&date_to=2017-06-08','/api/search?dataset=11&date_status=unreviewed']
paths+=['/api/search?q=EFTA02730271&date_from=2022-03-21&date_to=2022-03-21','/api/search?q=EFTA02730271&date_from=2022-01-19&date_to=2022-01-19','/api/search?q=EFTA02731630&date_from=2024-03-05&date_to=2024-03-05','/api/search?q=EFTA02731630&date_from=2024-03-04&date_to=2024-03-04','/api/search?q=EFTA02731729&date_from=2021-08-17&date_to=2021-08-17','/api/search?q=EFTA02731729&date_from=2021-08-16&date_to=2021-08-16','/api/search?q=EFTA02858495&date_from=2019-10-22&date_to=2019-10-22','/api/search?q=EFTA02858495&date_from=2019-10-21&date_to=2019-10-21','/api/words?date_from=2024-03-05&date_to=2024-03-05','/api/timeframes?date_from=2022-03-21&date_to=2022-03-21']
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
paths+=['/api/documents/EFTA00082132?page=2','/api/documents/EFTA00083354','/api/documents/EFTA00083989','/api/documents/EFTA00084759','/api/documents/EFTA00085769','/api/emails?document=EFTA00082132','/api/emails?document=EFTA00083354','/api/emails?document=EFTA00083989','/api/emails?document=EFTA00084759','/api/emails?document=EFTA00085769','/api/search?q=EFTA00083989&date_status=unreviewed']
paths+=['/api/search?q=EFTA00082132&date_from=2019-08-20&date_to=2019-08-20','/api/search?q=EFTA00082132&date_from=2019-08-15&date_to=2019-08-15','/api/search?q=EFTA00083354&date_from=2020-04-12&date_to=2020-04-12','/api/search?q=EFTA00083354&date_from=2020-04-11&date_to=2020-04-11','/api/search?q=EFTA00084759&date_from=2018-12-18&date_to=2018-12-18','/api/search?q=EFTA00085769&date_from=2021-07-29&date_to=2021-07-29','/api/search?q=EFTA00085769&date_from=2021-07-30&date_to=2021-07-30','/api/search?q=EFTA00083989&date_from=2010-03-01&date_to=2010-03-01','/api/timeframes?date_from=2020-04-12&date_to=2020-04-12','/api/words?date_from=2018-12-18&date_to=2018-12-18']
paths+=['/api/documents/EFTA01288154?page=2','/api/documents/EFTA01291697?page=94','/api/documents/EFTA01294998','/api/documents/EFTA01296188?page=24','/api/documents/EFTA01297550?page=9','/api/documents/EFTA01297550?page=14','/api/emails?document=EFTA01291697','/api/emails?document=EFTA01296188','/api/emails?document=EFTA01297550','/api/search?dataset=10&date_status=unreviewed']
paths+=['/api/search?q=EFTA01296188&date_from=2017-06-16&date_to=2017-06-16','/api/search?q=EFTA01294998&date_from=2015-02-11&date_to=2015-02-11','/api/search?q=EFTA01297550&date_from=1950-02-23&date_to=1950-02-23','/api/search?q=EFTA01291697&period_from=2015-01-01&period_to=2015-01-01','/api/search?q=EFTA01291697&period_from=2016-01-01&period_to=2016-01-01','/api/search?q=EFTA01288154&period_from=2018-12-31&period_to=2018-12-31','/api/search?q=EFTA01288154&date_from=2018-12-31&date_to=2018-12-31','/api/words?date_basis=reporting_period&date_from=2015-02-01&date_to=2015-02-28','/api/timeframes?date_from=2017-06-16&date_to=2017-06-16']
paths+=['/api/documents/EFTA00009794?page=2','/api/documents/EFTA01262782?page=2','/api/documents/EFTA01263329','/api/documents/EFTA01264396','/api/documents/EFTA02731414','/api/search?q=EFTA01263329&date_from=2019-01-08&date_to=2019-01-08','/api/search?q=EFTA01264396&date_from=2019-06-18&date_to=2019-06-18','/api/search?q=EFTA00009794&date_from=2022-11-14&date_to=2022-11-14','/api/search?q=EFTA01262782&date_from=2020-07-22&date_to=2020-07-22','/api/search?q=EFTA01264396&date_from=2005-01-01&date_to=2005-01-01','/api/timeframes?date_from=2019-01-08&date_to=2019-01-08']
paths+=['/api/documents/EFTA00006104?page=3','/api/documents/EFTA00008863?page=4','/api/documents/EFTA00008870?page=4','/api/documents/EFTA00009654?page=3','/api/documents/EFTA00009658?page=5','/api/search?q=EFTA00008863&date_from=2021-03-29&date_to=2021-03-29','/api/search?q=EFTA00009654&date_from=2021-11-24&date_to=2021-11-24','/api/search?q=EFTA00009658&date_from=2019-07-25&date_to=2019-07-25','/api/search?q=EFTA00008863&date_from=2002-10-07&date_to=2002-10-07','/api/search?q=EFTA00008870&date_from=2005-04-11&date_to=2005-04-11','/api/search?q=EFTA00009658&date_from=2019-07-24&date_to=2019-07-24']
paths+=['/api/documents/EFTA00003948?page=3','/api/documents/EFTA00004051?page=4','/api/documents/EFTA00006371?page=2','/api/documents/EFTA00008417','/api/documents/EFTA00008441','/api/search?q=EFTA00003948&date_status=uncertain','/api/search?q=EFTA00008441&date_status=uncertain','/api/search?q=EFTA00003948&date_from=2020-07-27&date_to=2020-07-27','/api/search?q=EFTA00008417&date_from=2019-08-12&date_to=2019-08-12']
paths+=['/api/documents/EFTA01262895?page=2','/api/documents/EFTA01263093?page=3','/api/documents/EFTA01263093?page=9','/api/search?q=EFTA01263093&date_from=2020-06-26&date_to=2020-06-26','/api/search?q=EFTA01262895&date_from=2019-07-12&date_to=2019-07-12','/api/search?q=EFTA01263093&date_from=2019-07-06&date_to=2019-07-06','/api/search?q=EFTA01263093&date_from=2020-07-06&date_to=2020-07-06','/api/timeframes?date_from=2020-06-26&date_to=2020-06-26']
# Page-scoped periods: inclusive edges, open bounds, union and filter intersections.
for extra in ['period_from=2015-01-31&period_to=2015-01-31',
              'period_from=2015-02-01&period_to=2015-02-01',
              'period_from=2015-01-31&period_to=2015-02-01',
              'period_to=2015-01-31', 'period_from=2015-12-31',
              'period_to=2014-12-31', 'period_from=2015-02-01&period_to=2015-02-28&person=jeffrey-epstein',
              'period_from=2015-02-01&period_to=2015-02-28&date_status=uncertain',
              'period_from=2015-02-01&period_to=2015-02-28&date_from=2015-01-01']:
    paths.append('/api/search?q=EFTA01291697&'+extra)
for query in ['date_from=2015-01-31&date_to=2015-02-01', 'date_to=2015-01-31',
              'date_from=2015-02-01&date_to=2015-02-28&person=jeffrey-epstein',
              'date_from=2015-02-01&date_to=2015-02-28&exclude=bank']:
    paths.append('/api/words?date_basis=reporting_period&'+query)
for month, first, last in [(1,88,94),(2,81,87),(12,1,9)]:
    result=catalog.search(q='EFTA01291697',period_from=f'2015-{month:02d}-01',period_to=f'2015-{month:02d}-01')
    assert result['results'][0]['matching_pages']==list(range(first,last+1))
    assert result['results'][0]['reporting_period_scope']['mode']=='reviewed_pages'
page_review=json.loads((ROOT/'data/pilot/2026-12-21-reporting-period-pages-02/review.json').read_text(encoding='utf-8'))
for row in page_review['reviews']:
    fid=row['file_id'];component=row['components'][0]
    for day in [component['period_start'],component['period_end']]:
        query=f'/api/search?q={fid}&period_from={day}&period_to={day}'
        paths.append(query)
        result=catalog.search(q=fid,period_from=day,period_to=day)
        assert result['results'][0]['matching_pages']==list(range(1,row['pdf_pages']+1))
        assert result['results'][0]['reporting_period_scope']['mode']=='reviewed_pages'
    after=(date.fromisoformat(component['period_end'])+timedelta(days=1)).isoformat()
    paths.extend([f'/api/search?q={fid}&period_from={after}',f'/api/documents/{fid}?page={row["pdf_pages"]}'])
    assert catalog.search(q=fid,period_from=after)['total_documents']==0
paths+=['/api/documents/EFTA01283668?page=7','/api/documents/EFTA01283668?page=14',
        '/api/search?q=EFTA01283668&period_from=2018-06-30&period_to=2018-06-30',
        '/api/words?date_basis=reporting_period&date_from=2018-06-01&date_to=2018-06-30']
for fid,day,page in [('EFTA00008599','2019-06-18',1),('EFTA00008716','2020-06-29',1),
                     ('EFTA00008874',None,18),('EFTA00008998',None,18),('EFTA00009664','2020-07-30',12)]:
    paths.extend([f'/api/documents/{fid}?page={page}',f'/api/search?q={fid}&date_status={"dated" if day else "uncertain"}'])
    if day:
        paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
        assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==1
    else:
        for wrong in ['1958-09-25','2020-06-29']:
            paths.append(f'/api/search?q={fid}&date_from={wrong}&date_to={wrong}')
            assert catalog.search(q=fid,date_from=wrong,date_to=wrong)['total_documents']==0
for day in ['2019-06-18','2020-06-29','2020-07-30']:
    paths.extend([f'/api/timeframes?date_from={day}&date_to={day}',f'/api/words?date_from={day}&date_to={day}'])
paths+=['/api/search?q=EFTA00008599&date_from=2004-09-16&date_to=2004-09-16',
        '/api/search?q=EFTA00009664&date_from=2020-07-29&date_to=2020-07-29',
        '/api/search?person=ghislaine-maxwell&dataset=6&date_from=2020-06-29&date_to=2020-06-29']
for fid,day,page in [('EFTA00006055',None,11),('EFTA00009550','2007-05-08',35),
                     ('EFTA00009676',None,37),('EFTA00039295','2008-01-24',1),('EFTA02731023','2023-07-24',13)]:
    paths.extend([f'/api/documents/{fid}?page={page}',f'/api/search?q={fid}&date_status={"dated" if day else "uncertain"}'])
    if day:
        paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
        assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==1
for fid,day in [('EFTA00006055','2019-10-15'),('EFTA00009676','2008-04-01'),
                ('EFTA00009550','2007-05-23'),('EFTA00039295','2008-02-11'),('EFTA02731023','2023-09-01')]:
    paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
    assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==0
for day in ['2007-05-08','2008-01-24','2023-07-24']:
    paths.extend([f'/api/timeframes?date_from={day}&date_to={day}',f'/api/words?date_from={day}&date_to={day}'])
paths.append('/api/search?person=jeffrey-epstein&dataset=12&date_from=2023-07-24&date_to=2023-07-24')
for fid,page in [('EFTA00009016',100),('EFTA00009116',113),('EFTA00009329',99),('EFTA00009428',2),('EFTA00009622',10)]:
    paths.extend([f'/api/documents/{fid}?page={page}',f'/api/search?q={fid}&date_status={"dated" if fid=="EFTA00009428" else "uncertain"}'])
for fid,day in [('EFTA00009116','2020-04-30'),('EFTA00009016','2019-10-18'),
                ('EFTA00009116','2019-10-18'),('EFTA00009329','2019-10-18'),
                ('EFTA00009428','2006-04-25'),('EFTA00009622','2006-07-19')]:
    paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
    assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==0
paths+=['/api/search?q=EFTA00009428&date_from=2006-07-19&date_to=2006-07-19',
        '/api/words?date_from=2006-07-19&date_to=2006-07-19',
        '/api/timeframes?date_from=2006-07-19&date_to=2006-07-19']
assert catalog.search(q='EFTA00009428',date_from='2006-07-19',date_to='2006-07-19')['total_documents']==1
for fid,day,page in [('EFTA00000001','2019-07-06',1),('EFTA00003927',None,2),
                     ('EFTA00008409','2025-03-11',1),('EFTA00039025',None,128),('EFTA02731465',None,8)]:
    paths.extend([f'/api/documents/{fid}?page={page}',f'/api/search?q={fid}&date_status={"dated" if day else "uncertain"}'])
    if day:
        paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
        assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==1
for fid,day in [('EFTA00003927','2020-07-27'),('EFTA00039025','2023-06-01'),
                ('EFTA00039025','2019-08-10'),('EFTA00008409','2017-07-24'),('EFTA00000002','2019-07-06')]:
    paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
    assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==0
for day in ['2019-07-06','2025-03-11']:
    paths.extend([f'/api/timeframes?date_from={day}&date_to={day}',f'/api/words?date_from={day}&date_to={day}'])
for fid in ['EFTA00000009','EFTA00000017','EFTA00000025','EFTA00000033','EFTA00000041','EFTA00000050']:
    paths.extend([f'/api/documents/{fid}',f'/api/search?q={fid}&date_status=uncertain',
                  f'/api/search?q={fid}&date_status=unreviewed',f'/api/search?q={fid}&date_from=2019-07-06&date_to=2019-07-06'])
    review=catalog.document(fid)['date_review']
    assert review['status']=='uncertain' and review['primary_date'] is None
    assert catalog.search(q=fid,date_from='2019-07-06',date_to='2019-07-06')['total_documents']==0
for fid in ['EFTA00003159','EFTA00003167','EFTA00003175','EFTA00003183','EFTA00003191','EFTA00003199','EFTA00003207']:
    paths.extend([f'/api/documents/{fid}',f'/api/search?q={fid}&date_status=uncertain',
                  f'/api/search?q={fid}&date_status=unreviewed',f'/api/search?q={fid}&date_from=2019-07-06&date_to=2019-07-06'])
    review=catalog.document(fid)['date_review']
    assert review['status']=='uncertain' and review['primary_date'] is None
    assert catalog.search(q=fid,date_from='2019-07-06',date_to='2019-07-06')['total_documents']==0
for fid in ['EFTA00003380','EFTA00003441','EFTA00008425','EFTA00008433','EFTA00008449','EFTA00008457']:
    paths.extend([f'/api/documents/{fid}',f'/api/search?q={fid}&date_status=uncertain',
                  f'/api/search?q={fid}&date_status=unreviewed',f'/api/search?q={fid}&date_from=2025-03-11&date_to=2025-03-11'])
    review=catalog.document(fid)['date_review']
    assert review['status']=='uncertain' and review['primary_date'] is None
    assert catalog.search(q=fid,date_from='2025-03-11',date_to='2025-03-11')['total_documents']==0
for fid,page in [('EFTA00004105',52),('EFTA00004250',98),('EFTA00005878',21),('EFTA02731260',81)]:
    paths.extend([f'/api/documents/{fid}?page={page}',f'/api/search?q={fid}&date_status=uncertain',f'/api/search?q={fid}&date_status=unreviewed'])
    assert catalog.document(fid)['date_review']['status']=='uncertain'
for fid,day in [('EFTA00004105','2025-03-10'),('EFTA00004105','2005-10-24'),
                ('EFTA00004250','2020-07-27'),('EFTA00005878','2019-03-19'),
                ('EFTA02731260','2012-05-10'),('EFTA02731260','2012-06-14')]:
    paths.append(f'/api/search?q={fid}&date_from={day}&date_to={day}')
    assert catalog.search(q=fid,date_from=day,date_to=day)['total_documents']==0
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
