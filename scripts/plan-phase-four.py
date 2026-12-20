"""Freeze fifteen fresh provenance-backed PDF URLs; no network or downloads."""
import csv,hashlib,importlib.util,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/pilot/2026-12-20-phase-04'
WAVE=ROOT/'data/pilot/2026-12-20-wave-21'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
    assert not OUT.exists() and not WAVE.exists(),'Retain frozen plans; do not regenerate'
    spec=importlib.util.spec_from_file_location('catalog_pass',ROOT/'scripts/check-catalog-pass.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    registry_path=ROOT/'data/pilot/viewer-batches.json';registry=read(registry_path)
    selections=[ROOT/'data/pilot/2026-11-01/selection.json']+[ROOT/b['path']/'selection.json' for b in registry['batches']]
    for b in registry['batches']:
        for name,h in b['evidence_sha256'].items():assert sha(ROOT/b['path']/name)==h
    excluded={r['url'] for p in selections for r in read(p)['files']};assert len(excluded)==250
    bundle=ROOT/'site-dist/data/pilot.json';published=read(bundle)['documents'];assert {d['url'] for d in published.values()}==excluded
    sources=[];files=[];coverage=[]
    for ds in [9,10,11]:
        folder=ROOT/f'data/catalog/2026-12-20-dataset-{ds}-pages-61-70';checker.validate(folder);meta=read(folder/'catalog-pass.json')
        with (folder/'files.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
        pool=sorted([r for r in rows if r['extension']=='.pdf' and r['url'] not in excluded],key=lambda r:(int(r['listing_page']),r['url']))
        assert len(pool)==len({r['url'] for r in pool})==(499 if ds==9 else 500)
        sources.append(dict(dataset=ds,catalog_pass=(folder/'catalog-pass.json').relative_to(ROOT).as_posix(),catalog_pass_sha256=sha(folder/'catalog-pass.json'),files_csv=(folder/'files.csv').relative_to(ROOT).as_posix(),files_csv_sha256=sha(folder/'files.csv'),eligible_observed_pdf_urls=len(pool)))
        positions=[i*(len(pool)-1)//4 for i in range(5)]
        for position in positions:
            r=pool[position];snapshot=ROOT/r['snapshot'];s=read(snapshot)
            assert sha(snapshot)==r['snapshot_sha256'] and dict(href=r['url'],label=r['filename']) in s['file_links']
            assert r['url']=='https://www.justice.gov/epstein/files/DataSet%20'+str(ds)+'/'+r['filename']
            files.append(dict(dataset=ds,file_id=r['filename'][:-4],filename=r['filename'],url=r['url'],first_seen=r['observed_at'],last_seen=r['observed_at'],listing_pages_observed=r['listing_page'],download_status='not_downloaded',bytes='',source_sha256='',pdf_pages='',extraction_status='not_processed',first_observed_listing_page=int(r['listing_page']),observed_pool_size=len(pool),zero_based_pool_position=position,listing_evidence=dict(dataset=ds,url=r['url'],listing_page=int(r['listing_page']),observed_at=r['observed_at'],source_url=s['source_url'],snapshot=r['snapshot'],snapshot_sha256=r['snapshot_sha256'],representation=s['representation'])))
        coverage.append(dict(dataset=ds,eligible_observed_pdfs=len(pool),selected=5,positions=positions))
    assert len(files)==len({r['url'] for r in files})==15 and not excluded.intersection(r['url'] for r in files)
    completion=ROOT/'data/pilot/2026-12-20-phase-03-completion/coverage-audit.json'
    plan=dict(schema_version=1,planned_on='2026-12-20',status='planned_not_downloaded',source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),public_source_revision=read(ROOT/'site-dist/build-info.json')['source_revision'],public_bundle_sha256=sha(bundle),source_catalogs=sources,excluded_processed_urls=250,exclusion_selection_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in selections},registry_sha256=sha(registry_path),prior_completion_audit_sha256=sha(completion),method='Five evenly spaced positions in each fresh dataset9/10/11 PDF pool observed on listing pages61–70. Deterministic non-random coverage sample, not representative; no size/topic/date/identity predictions. Exact listed URLs only; all250published URLs excluded. Availability requires normal-browser acquisition.',limits=dict(max_file_bytes=67108864,max_wave_bytes=134217728,max_expansion_bytes=536870912,extraction_timeout_seconds_per_file=120,active_evidence_cache_limit_bytes=2147483648,min_free_disk_bytes=1073741824,paid_ocr=False,live_ai=False),catalog_limits='Fresh observations cover only ten listing pages per dataset; remaining pagination not complete. Historical/new union25,947dataset/URLpairs,25,479PDFs and468other formats;not unique content/current release. Datasets9/10/11nextunobserved71;M4Aexcluded from PDFplan.',first_wave=dict(dataset=11,files=5,reason='Begin with dataset11; its prior phase03fivePDFs totaled9pages. Historical workload signal only, not a prediction of the new files; reassess after this five-file wave.'),coverage=coverage,files=files)
    OUT.mkdir();write(OUT/'selection.json',plan)
    write(OUT/'first-wave.json',dict(schema_version=1,status='planned_not_downloaded',parent_selection=(OUT/'selection.json').relative_to(ROOT).as_posix(),parent_selection_sha256=sha(OUT/'selection.json'),dataset=11,files=[r for r in files if r['dataset']==11]))
    WAVE.mkdir();wave=dict(plan,parent_selection=(OUT/'selection.json').relative_to(ROOT).as_posix(),parent_selection_sha256=sha(OUT/'selection.json'),current_registered_documents=250,current_registry_sha256=sha(registry_path),method='First phase04wave:five frozen dataset11parent rows retained;normal-browser Downloads handoff,no source acquired or fresh file availability claim.',files=[r for r in files if r['dataset']==11]);write(WAVE/'selection.json',wave)
    print('PASS all source-page projections and pins,250exclusions,15distinct provenance-backed URLs and5exact first-wave parent rows. No downloads.')
    for r in files:print(r['dataset'],r['file_id'],r['first_observed_listing_page'],r['zero_based_pool_position'])
if __name__=='__main__':main()
