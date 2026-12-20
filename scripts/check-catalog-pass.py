"""Validate a frozen browser-link observation pass without network access."""
import argparse,collections,csv,hashlib,json
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def validate(folder):
    folder=folder.resolve();assert folder.is_relative_to(ROOT/'data/catalog')
    m=read(folder/'catalog-pass.json');ds=m['dataset'];rows=csvrows(folder/'files.csv')
    assert sha(folder/'files.csv')==m['files_csv_sha256']
    historical=ROOT/'data/catalog/2026-11-07/files.csv';assert sha(historical)==m['historical_catalog_sha256']
    assert sha(ROOT/'data/catalog/2026-11-07/provenance.csv')==m['historical_provenance_sha256']
    collected=[];numbers=[]
    for entry in m['pages']:
        path=(ROOT/entry['snapshot']).resolve();assert path.is_relative_to(folder) and sha(path)==entry['snapshot_sha256']
        s=read(path);page=entry['page'];numbers.append(page)
        assert s['source_url']==entry['source_url'] and s['observed_at']==entry['observed_at'] and s['dataset']==ds and s['listing_page']==page
        assert s['representation']==entry['representation']=='browser_link_dom_projection'
        parsed=urlsplit(s['source_url']);assert parsed.scheme=='https' and parsed.netloc=='www.justice.gov' and parsed.path==f'/epstein/doj-disclosures/data-set-{ds}-files' and parse_qs(parsed.query)=={'page':[str(page)]}
        assert s['next_page_url']==entry['next_page_url']==s['source_url'].split('?')[0]+'?page='+str(page+1)
        assert len(s['file_links'])==entry['file_count']==50
        for f in s['file_links']:
            assert f['href']==f'https://www.justice.gov/epstein/files/DataSet%20{ds}/'+f['label'] and '/' not in f['label']
            collected.append(dict(dataset=str(ds),filename=f['label'],url=f['href'],extension=Path(f['label']).suffix,listing_page=str(page),observed_at=s['observed_at'],snapshot=entry['snapshot'],snapshot_sha256=entry['snapshot_sha256'],download_status='not_downloaded'))
    assert numbers==list(range(numbers[0],numbers[0]+len(numbers))) and len(numbers)==m['observed_pages']==10
    assert m['next_unobserved_listing_page']==numbers[-1]+1 and m['next_page_url']==m['pages'][-1]['next_page_url']
    assert rows==collected
    pairs={(int(r['dataset']),r['url']) for r in rows};old={(int(r['dataset']),r['url']) for r in csvrows(historical)}
    assert len(rows)==len(pairs)==m['observed_url_pairs']==500 and dict(collections.Counter(r['extension'] for r in rows))==m['extensions']
    assert len(pairs-old)==m['new_vs_historical_url_pairs'] and len(pairs&old)==m['already_historical_url_pairs']
    union=old|pairs
    for prior in m.get('prior_passes',[]):
        path=(ROOT/prior['path']).resolve();assert path.is_relative_to(ROOT/'data/catalog') and sha(path)==prior['sha256']
        pm=read(path);pcsv=path.parent/'files.csv';assert sha(pcsv)==prior['files_csv_sha256']==pm['files_csv_sha256']
        union.update((int(r['dataset']),r['url']) for r in csvrows(pcsv))
    published=read(ROOT/'site-dist/data/pilot.json')['documents'].values()
    published={(d['dataset'],d['url']) for d in published}
    if sha(ROOT/'site-dist/data/pilot.json')==m['public_bundle_sha256']:
        assert len(pairs&published)==m['already_published_url_pairs']
        pdfs={x for x in union if x[1].endswith('.pdf')}
        totals=m.get('union_with_historical_and_prior_passes',m.get('union_with_historical'))
        assert totals==dict(observed_url_pairs=len(union),observed_pdf_url_pairs=len(pdfs),other_format_url_pairs=len(union)-len(pdfs),remaining_pdf_url_pairs=len(pdfs-published))
    assert m['current_release_total'] is None
    print(f'PASS {len(numbers)} source-page projections,500exact CSV/link pairs,hash pins,sequential pagination,formats{m["extensions"]} and historical overlap. No network or downloads.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);validate(p.parse_args().out)
