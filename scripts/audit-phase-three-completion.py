"""Freeze an offline coverage/workload checkpoint; no network calls or acquisition."""
import collections,csv,hashlib,json,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/pilot/2026-12-20-phase-03-completion'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def main():
    assert not OUT.exists(),'Frozen audit exists; do not regenerate'
    catalog=ROOT/'data/catalog/2026-11-07';registry_path=ROOT/'data/pilot/viewer-batches.json';registry=read(registry_path)
    baseline=ROOT/'data/pilot/2026-12-20-phase-03/coverage-audit.json';parent=baseline.parent/'selection.json';plan=read(parent)
    assert sha(parent)=='90eebe979821d7c73e9eb66af7e87fea2d46fdf4108f85ff7f7e2e22a850258f'
    assert sha(baseline)==plan['coverage_audit_sha256']
    assert sha(catalog/'files.csv')==plan['source_catalog_sha256'] and sha(catalog/'provenance.csv')==plan['source_provenance_sha256']
    bundle_path=ROOT/'site-dist/data/pilot.json';bundle=read(bundle_path);info=read(ROOT/'site-dist/build-info.json')
    assert info['source_revision']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert info['data_bytes']==bundle_path.stat().st_size
    selections=[ROOT/'data/pilot/2026-11-01/selection.json']+[ROOT/b['path']/'selection.json' for b in registry['batches']]
    for batch in registry['batches']:
        for name,h in batch['evidence_sha256'].items():assert sha(ROOT/batch['path']/name)==h
    selected={(int(r['dataset']),r['url']) for p in selections for r in read(p)['files']}
    docs=list(bundle['documents'].values());published={(d['dataset'],d['url']) for d in docs}
    assert selected==published and len(docs)==len(published)==250 and sum(len(d['pages']) for d in docs)==3272
    assert bundle['overview']['date_status_counts']==dict(dated=106,uncertain=84,unreviewed=60)
    observed_rows=rows(catalog/'files.csv');provenance=rows(catalog/'provenance.csv');meta=read(catalog/'catalog.json')
    observed={(int(r['dataset']),r['url']) for r in observed_rows};pdfs={(d,u) for d,u in observed if u.lower().endswith('.pdf')}
    assert len(observed)==24447 and len(pdfs)==23980 and published<=pdfs
    phase_urls={r['url'] for r in plan['files']};assert len(phase_urls)==25
    phase_docs=[d for d in docs if d['url'] in phase_urls];assert len(phase_docs)==25 and all(d['date_review']['status']!='unreviewed' for d in phase_docs)
    waves=[];objects={};source_bytes=0;ocr_attempts=0
    for n in range(16,21):
        folder=ROOT/f'data/pilot/2026-12-20-wave-{n}';downloads=read(folder/'downloads.json')['files']
        manifest=ROOT/f'data/archive/manifest-2026-12-20-wave-{n}-dates.json';proof=ROOT/f'data/archive/verification-2026-12-20-wave-{n}-dates.json';m=read(manifest);v=read(proof)
        assert v['status']=='complete_inventory_restore_verified' and v['manifest_sha256']==sha(manifest) and v['files']==m['file_count'] and v['bytes']==m['total_bytes']
        assert len(downloads)==5 and all(r['status']=='downloaded' and r['url'] in phase_urls for r in downloads)
        for f in m['files']:
            path=ROOT/f['local_path'];assert path.stat().st_size==f['bytes'] and sha(path)==f['sha256'];objects[f['sha256']]=f['bytes']
        current={f.relative_to(ROOT).as_posix() for f in folder.rglob('*') if f.is_file()};assert current=={f['local_path'] for f in m['files']}
        attempts=sum(len(read(folder/e['review_file'])['ocr_attempts']) for e in read(folder/'ocr-review-index.json')['reviews'])
        q=read(folder/'quality-review.json');source_bytes+=q['bytes'];ocr_attempts+=attempts
        waves.append(dict(wave=n,source_bytes=q['bytes'],pages=q['pages'],acquisition_inspected_pages=q['visually_inspected_pages'],local_ocr_attempts=attempts,correspondence_occurrences=q['parsed_email_occurrences'],archive_files=m['file_count'],archive_bytes=m['total_bytes'],manifest_sha256=sha(manifest),verification_sha256=sha(proof)))
    assert source_bytes==13088755 and sum(w['pages'] for w in waves)==280
    dataset_rows=[]
    for ds in range(1,13):
        dsdocs=[d for d in docs if d['dataset']==ds];dates=collections.Counter(d['date_review']['status'] for d in dsdocs);listing=next(r for r in meta['datasets'] if r['dataset']==ds);email=[r for r in bundle['emails']['records'] if r['dataset']==ds]
        dataset_rows.append(dict(dataset=ds,observed_pdf_url_pairs=sum(d==ds for d,u in pdfs),published_pdfs=len(dsdocs),remaining_observed_pdf_url_pairs=sum(d==ds for d,u in pdfs-published),published_pages=sum(len(d['pages']) for d in dsdocs),date_status_counts={k:dates[k] for k in ['dated','uncertain','unreviewed']},correspondence_occurrences=len(email),scoped_correspondence_reviews=sum(bool(r.get('source_review')) for r in email),lossless_body_partitions=sum(bool(r.get('body_partition')) for r in email),historical_listing_coverage=listing['listing_coverage'],next_unobserved_listing_page=listing['next_unobserved_listing_page']))
    backlog=[dict(file_id=d['id'],dataset=d['dataset'],pages=len(d['pages']),url=d['url']) for d in sorted(docs,key=lambda d:(d['dataset'],d['id'])) if d['date_review']['status']=='unreviewed'];assert len(backlog)==60
    active=sum(f.stat().st_size for f in (ROOT/'data/pilot').rglob('*') if f.is_file())
    audit=dict(schema_version=1,audited_on='2026-12-20',source_revision=info['source_revision'],scope='Offline pinned published-bundle,registry,historical catalog and local phase03archive-proof audit. No fresh DOJ availability,current completeness,remote R2 listing or billing check.',public_bundle_sha256=sha(bundle_path),registry_sha256=sha(registry_path),catalog_sha256=sha(catalog/'files.csv'),provenance_sha256=sha(catalog/'provenance.csv'),baseline_audit_sha256=sha(baseline),phase_03_selection_sha256=sha(parent),catalog_last_observed_at=max(r['observed_at'] for r in provenance),published_pdfs=len(docs),published_pages=sum(len(d['pages']) for d in docs),observed_url_pairs=len(observed),observed_pdf_url_pairs=len(pdfs),remaining_observed_pdf_url_pairs=len(pdfs-published),other_observed_format_url_pairs=len(observed-pdfs),current_release_total=None,date_status_counts=bundle['overview']['date_status_counts'],correspondence=dict(occurrences=len(bundle['emails']['records']),scoped_reviews=sum(bool(r.get('source_review')) for r in bundle['emails']['records']),lossless_partitions=sum(bool(r.get('body_partition')) for r in bundle['emails']['records']),verified_unique_messages=None,contact_rankings_ready=False),phase_03=dict(selected=25,acquired=25,integrated=25,primary_date_reviewed=25,source_bytes=source_bytes,pages=280,source_quality_inspected_pages=sum(w['acquisition_inspected_pages'] for w in waves),local_ocr_attempts=ocr_attempts,unique_current_archive_objects=len(objects),unique_current_archive_bytes=sum(objects.values()),waves=waves),active_local_pilot_bytes_before_audit=active,active_cache_limit_bytes=2147483648,active_cache_headroom_bytes=2147483648-active,limits='Retain64MiB/file,128MiB/wave,512MiB/expansion,120sec native extraction/file,2GiBactive pilot and1GiBfree-disk reserve. No paidOCR/liveAI. Local pilot bytes exclude Downloads,tmpQA,dependencies and restored temporary verification files. Archive bytes exclude historical superseded snapshots and are not a fresh remote billing total.',datasets=dataset_rows)
    assert sum(r['published_pdfs'] for r in dataset_rows)==250 and sum(r['remaining_observed_pdf_url_pairs'] for r in dataset_rows)==23730
    OUT.mkdir();(OUT/'coverage-audit.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8');(OUT/'date-review-backlog.json').write_text(json.dumps(dict(schema_version=1,scope='Existing published documents with unreviewed primary dates; not a new acquisition plan or a claim that dates are recoverable.',registry_sha256=sha(registry_path),documents=backlog),indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(published_pdfs=250,pages=3272,remaining_observed_pdf_pairs=23730,local_pilot_bytes=active,phase_03=audit['phase_03']),indent=2))
    for r in dataset_rows:print(r['dataset'],r['observed_pdf_url_pairs'],r['published_pdfs'],r['published_pages'],r['date_status_counts'],r['remaining_observed_pdf_url_pairs'])
    print('PASS registry pins,published/source equality,historical catalog,all25completion,5final archive proofs/current inventories,per-dataset totals and60-document backlog. Original baseline unchanged;no network or source acquisition.')
if __name__=='__main__':main()
