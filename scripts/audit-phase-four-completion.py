"""Freeze an offline phase04 coverage and archive-proof checkpoint, without acquisition."""
import collections,csv,hashlib,json,shutil,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/pilot/2026-12-20-phase-04-completion'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

def main():
    assert not OUT.exists(),'Frozen audit exists; do not regenerate'
    parent=ROOT/'data/pilot/2026-12-20-phase-04/selection.json';plan=read(parent)
    assert len(plan['files'])==15 and len({r['url'] for r in plan['files']})==15
    prior=ROOT/'data/pilot/2026-12-20-phase-03-completion/coverage-audit.json'
    assert sha(prior)==plan['prior_completion_audit_sha256']
    for name,h in plan['exclusion_selection_sha256'].items():assert sha(ROOT/name)==h
    catalog=ROOT/'data/catalog/2026-11-07';allrows=rows(catalog/'files.csv');provenance=rows(catalog/'provenance.csv');meta=read(catalog/'catalog.json');passes=[]
    for source in plan['source_catalogs']:
        cp=ROOT/source['catalog_pass'];fp=ROOT/source['files_csv']
        assert sha(cp)==source['catalog_pass_sha256'] and sha(fp)==source['files_csv_sha256']
        result=subprocess.run([sys.executable,str(ROOT/'scripts/check-catalog-pass.py'),'--out',str(cp.parent)],cwd=ROOT,capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
        value=read(cp);fresh=rows(fp);allrows.extend(fresh)
        passes.append(dict(dataset=source['dataset'],catalog_pass=source['catalog_pass'],catalog_pass_sha256=sha(cp),files_csv_sha256=sha(fp),observed_pages=value['observed_pages'],next_unobserved_listing_page=value['next_unobserved_listing_page']))
    assert sha(catalog/'files.csv')==read(ROOT/plan['source_catalogs'][0]['catalog_pass'])['historical_catalog_sha256']
    assert sha(catalog/'provenance.csv')==read(ROOT/plan['source_catalogs'][0]['catalog_pass'])['historical_provenance_sha256']
    observed={(int(r['dataset']),r['url']) for r in allrows};pdfs={(ds,u) for ds,u in observed if u.lower().endswith('.pdf')}
    assert len(observed)==25947 and len(pdfs)==25479
    registry_path=ROOT/'data/pilot/viewer-batches.json';registry=read(registry_path)
    selections=[ROOT/'data/pilot/2026-11-01/selection.json']+[ROOT/b['path']/'selection.json' for b in registry['batches']]
    for b in registry['batches']:
        for name,h in b['evidence_sha256'].items():assert sha(ROOT/b['path']/name)==h
    selected={(int(r['dataset']),r['url']) for p in selections for r in read(p)['files']}
    bundle_path=ROOT/'site-dist/data/pilot.json';bundle=read(bundle_path);info=read(ROOT/'site-dist/build-info.json');docs=list(bundle['documents'].values())
    assert info['source_revision']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    assert info['data_bytes']==bundle_path.stat().st_size
    published={(d['dataset'],d['url']) for d in docs}
    assert selected==published and published<=pdfs and len(docs)==265 and sum(len(d['pages']) for d in docs)==3434
    assert bundle['overview']['date_status_counts']==dict(dated=116,uncertain=89,unreviewed=60)
    phase_urls={r['url'] for r in plan['files']};phase_docs=[d for d in docs if d['url'] in phase_urls]
    assert len(phase_docs)==15 and collections.Counter(d['date_review']['status'] for d in phase_docs)==dict(dated=10,uncertain=5)
    waves=[];objects={};acquired=set()
    for n in [21,22,23]:
        folder=ROOT/f'data/pilot/2026-12-20-wave-{n}';download=read(folder/'downloads.json')['files'];sel=read(folder/'selection.json')
        assert sel['parent_selection_sha256']==sha(parent) and len(download)==5
        expected=[r for r in plan['files'] if r['dataset']=={21:11,22:9,23:10}[n]];assert sel['files']==expected
        assert {r['url'] for r in download}=={r['url'] for r in expected} and all(r['status']=='downloaded' for r in download)
        acquired.update(r['url'] for r in download)
        manifest=ROOT/f'data/archive/manifest-2026-12-20-wave-{n}-dates.json';proof=ROOT/f'data/archive/verification-2026-12-20-wave-{n}-dates.json';m=read(manifest);v=read(proof)
        assert v['status']=='complete_inventory_restore_verified' and v['originals_preserved'] and v['manifest_sha256']==sha(manifest)
        assert v['files']==m['file_count']==len(m['files']) and v['bytes']==m['total_bytes']==sum(f['bytes'] for f in m['files'])
        for f in m['files']:
            fp=ROOT/f['local_path'];assert fp.is_file() and fp.stat().st_size==f['bytes'] and sha(fp)==f['sha256'];objects[f['sha256']]=f['bytes']
        expected_objects={(f['sha256'],f['bytes'],f['object_key']) for f in m['files']}
        assert expected_objects=={(o['sha256'],o['bytes'],o['object_key']) for o in v['objects']}
        assert v['unique_objects']==len(expected_objects)
        assert {f.relative_to(ROOT).as_posix() for f in folder.rglob('*') if f.is_file()}=={f['local_path'] for f in m['files']}
        q=read(folder/'quality-review.json');ocr=sum(len(read(folder/x['review_file'])['ocr_attempts']) for x in read(folder/'ocr-review-index.json')['reviews']);corr=read(folder/'correspondence-review-summary.json')
        waves.append(dict(wave=n,source_bytes=q['bytes'],pages=q['pages'],acquisition_inspected_pages=q['visually_inspected_pages'],local_ocr_attempts=ocr,correspondence_occurrences=corr['candidate_occurrences'],scoped_reviews=corr['reviewed_candidates'],body_partitions=corr['body_partitions'],archive_files=m['file_count'],archive_bytes=m['total_bytes'],manifest_sha256=sha(manifest),verification_sha256=sha(proof)))
    assert acquired==phase_urls and sum(w['source_bytes'] for w in waves)==16969555 and sum(w['pages'] for w in waves)==162
    email=bundle['emails']['records'];dates=[dict(file_id=d['id'],dataset=d['dataset'],pages=len(d['pages']),url=d['url']) for d in sorted(docs,key=lambda d:(d['dataset'],d['id'])) if d['date_review']['status']=='unreviewed'];assert len(dates)==60
    tf=bundle['timeframe_index']['documents'];briefs=[d for d in tf if d.get('brief')];dated_without=[d['id'] for d in tf if d['date_status']=='dated' and not d.get('brief')]
    assert len(briefs)==36 and len(dated_without)==80
    period_docs=[d for d in bundle['word_index']['documents'] if d.get('reporting_periods')];assert len(period_docs)==12
    dataset_rows=[]
    for ds in range(1,13):
        group=[d for d in docs if d['dataset']==ds];ec=[r for r in email if r['dataset']==ds];old=next(r for r in meta['datasets'] if r['dataset']==ds)
        dataset_rows.append(dict(dataset=ds,observed_pdf_url_pairs=sum(d==ds for d,u in pdfs),published_pdfs=len(group),published_pages=sum(len(d['pages']) for d in group),remaining_observed_pdf_url_pairs=sum(d==ds for d,u in pdfs-published),date_status_counts={s:sum(d['date_review']['status']==s for d in group) for s in ['dated','uncertain','unreviewed']},correspondence_occurrences=len(ec),scoped_reviews=sum(bool(r.get('source_review')) for r in ec),lossless_partitions=sum(bool(r.get('body_partition')) for r in ec),next_unobserved_listing_page=71 if ds in [9,10,11] else old['next_unobserved_listing_page'],listing_scope='Historical0–60 plus separate December61–70 observations,not refreshed complete release' if ds in [9,10,11] else old['listing_coverage']))
    historical_last_observed=max(r['observed_at'] for r in provenance)
    for r in allrows:r.setdefault('observed_at',historical_last_observed)
    active=sum(f.stat().st_size for f in (ROOT/'data/pilot').rglob('*') if f.is_file());free=shutil.disk_usage(ROOT).free
    assert active<2147483648 and free>1073741824
    phase=dict(selected=15,acquired=15,integrated=15,primary_date_reviewed=15,date_status_counts=dict(dated=10,uncertain=5),source_bytes=16969555,pages=162,acquisition_inspected_pages=sum(w['acquisition_inspected_pages'] for w in waves),local_ocr_attempts=sum(w['local_ocr_attempts'] for w in waves),scoped_correspondence_reviews=sum(w['scoped_reviews'] for w in waves),body_partitions=sum(w['body_partitions'] for w in waves),unique_current_archive_objects=len(objects),unique_current_archive_bytes=sum(objects.values()),waves=waves)
    audit=dict(schema_version=1,audited_on='2026-12-20',source_revision=info['source_revision'],scope='Offline pinned catalog/registry/public bundle/local archive-proof audit;no fresh DOJ availability/completeness or remote R2 listing/billing check.',public_bundle_sha256=sha(bundle_path),registry_sha256=sha(registry_path),phase_04_selection_sha256=sha(parent),prior_completion_audit_sha256=sha(prior),historical_catalog_sha256=sha(catalog/'files.csv'),historical_provenance_sha256=sha(catalog/'provenance.csv'),catalog_passes=passes,last_observed_at=max(r['observed_at'] for r in allrows),published_pdfs=265,published_pages=3434,observed_url_pairs=len(observed),observed_pdf_url_pairs=len(pdfs),remaining_observed_pdf_url_pairs=len(pdfs-published),other_format_url_pairs=len(observed-pdfs),current_release_total=None,date_status_counts=bundle['overview']['date_status_counts'],correspondence=dict(occurrences=len(email),scoped_reviews=sum(bool(r.get('source_review')) for r in email),lossless_partitions=sum(bool(r.get('body_partition')) for r in email),without_scoped_review=sum(not r.get('source_review') for r in email),without_body_partition=sum(not r.get('body_partition') for r in email),verified_unique_messages=None,contact_rankings_ready=False),source_checked_briefs=len(briefs),date_evidence_only=len(dated_without),reporting_period_documents=len(period_docs),phase_04=phase,active_local_pilot_bytes_before_audit=active,active_cache_limit_bytes=2147483648,active_cache_headroom_bytes=2147483648-active,free_disk_bytes_at_audit=free,limits='64MiB/file,128MiB/wave,512MiB/phase,120sec native extraction/file,2GiBactivepilot,1GiBfree disk. Pilot bytes exclude Downloads,tmpQA,dependencies;archive bytes cover three final snapshots only,not wholebucket/billing. No cleanup,paidOCR or liveAI.',datasets=dataset_rows)
    assert sum(r['remaining_observed_pdf_url_pairs'] for r in dataset_rows)==25214
    assert audit['correspondence']['occurrences']==275 and audit['correspondence']['scoped_reviews']==201 and audit['correspondence']['lossless_partitions']==130
    OUT.mkdir();write(OUT/'coverage-audit.json',audit);write(OUT/'date-review-backlog.json',dict(schema_version=1,registry_sha256=sha(registry_path),scope='Already published documents with unreviewed primary dates;no acquisition plan or promise that dates are recoverable.',documents=dates))
    write(OUT/'review-backlogs.json',dict(schema_version=1,public_bundle_sha256=sha(bundle_path),uncertain_primary_dates=[d['id'] for d in docs if d['date_review']['status']=='uncertain'],correspondence_without_scoped_review=[r['id'] for r in email if not r.get('source_review')],correspondence_without_body_partition=[r['id'] for r in email if not r.get('body_partition')],dated_without_source_checked_brief=dated_without,scope='Coverage gaps only,not verified unique messages,automatically resolvable dates or instruction to force body partitions/briefs.'))
    print(json.dumps(dict(published_pdfs=265,pages=3434,remaining_observed_pdf_pairs=25214,phase_04=phase,local_pilot_bytes=active,headroom_bytes=2147483648-active),indent=2))
    print('PASS frozen parent/catalog pins,all registry evidence,exact published/source equality,15completed selections,three final archive proofs/current inventories and review backlogs;no network/acquisition/cleanup.')

if __name__=='__main__':main()
