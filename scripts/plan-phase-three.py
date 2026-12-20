"""Freeze a source-bound coverage audit and 25-URL expansion; no network calls."""
import collections,hashlib,importlib.util,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/pilot/2026-12-20-phase-03'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def main():
 if any((OUT/n).exists() for n in ['selection.json','coverage-audit.json','first-wave.json']):raise ValueError('Frozen plan exists; do not regenerate')
 spec=importlib.util.spec_from_file_location('planner',ROOT/'scripts/plan-expansion.py');planner=importlib.util.module_from_spec(spec);spec.loader.exec_module(planner)
 catalog=ROOT/'data/catalog/2026-11-07';registry_path=ROOT/'data/pilot/viewer-batches.json';registry=read(registry_path)
 assert sha(catalog/'files.csv')=='d87502768f24036dc00053b0d1653720117fe39661308f26f7c180cc44940042'
 selections=[ROOT/'data/pilot/2026-11-01/selection.json']+[ROOT/b['path']/'selection.json' for b in registry['batches']]
 for b in registry['batches']:
  for name,h in b['evidence_sha256'].items():assert sha(ROOT/b['path']/name)==h
 excluded={r['url'] for path in selections for r in read(path)['files']};assert len(excluded)==225
 bundle_path=ROOT/'site-dist/data/pilot.json';bundle=read(bundle_path);info=read(ROOT/'site-dist/build-info.json')
 assert info['source_revision']==subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 assert len(bundle['documents'])==225 and {d['url'] for d in bundle['documents'].values()}==excluded
 assert bundle['overview']['date_status_counts']==dict(dated=88,uncertain=77,unreviewed=60)
 rows=planner.read_csv(catalog/'files.csv');provenance=planner.read_csv(catalog/'provenance.csv');meta=read(catalog/'catalog.json')
 observed={(int(r['dataset']),r['url']) for r in rows};pdfs={(int(r['dataset']),r['url']) for r in rows if r['url'].lower().endswith('.pdf')}
 assert len(observed)==24447 and len(pdfs)==23980
 assert {(d['dataset'],d['url']) for d in bundle['documents'].values()}<=pdfs
 parent=ROOT/'data/pilot/2026-11-15-phase-02/selection.json';phase2=read(parent);phase2_urls={f['url'] for f in phase2['files']}
 assert sha(parent)=='d9eefb80104861bf979ee3905e593f72029c94e4532a0265b30452df76fa8207'
 assert len(phase2_urls)==25 and phase2_urls<=excluded
 assert all(d['date_review']['status']!='unreviewed' for d in bundle['documents'].values() if d['url'] in phase2_urls)
 candidates,coverage=planner.choose(rows,excluded,per_dataset=5);selected=[r for r in candidates if r['dataset'] in (8,9,10,11,12)]
 assert len(selected)==len({r['url'] for r in selected})==25 and not excluded.intersection(r['url'] for r in selected)
 for r in selected:
  evidence=[e for e in provenance if e['url']==r['url'] and int(e['dataset'])==r['dataset'] and int(e['listing_page'])==r['first_observed_listing_page']]
  assert evidence;r['listing_evidence']=max(evidence,key=lambda e:e['observed_at'])
 dataset_rows=[]
 for dataset in range(1,13):
  docs=[d for d in bundle['documents'].values() if d['dataset']==dataset];dates=collections.Counter(d['date_review']['status'] for d in docs);listing=next(d for d in meta['datasets'] if d['dataset']==dataset)
  email=[r for r in bundle['emails']['records'] if r['dataset']==dataset]
  dataset_rows.append(dict(dataset=dataset,observed_url_pairs=sum(ds==dataset for ds,u in observed),observed_pdf_url_pairs=sum(ds==dataset for ds,u in pdfs),published_pdfs=len(docs),published_pages=sum(len(d['pages']) for d in docs),date_status_counts={k:dates[k] for k in ['dated','uncertain','unreviewed']},correspondence_occurrences=len(email),scoped_correspondence_reviews=sum(bool(r.get('source_review')) for r in email),lossless_body_partitions=sum(bool(r.get('body_partition')) for r in email),historical_listing_coverage=listing['listing_coverage'],next_unobserved_listing_page=listing['next_unobserved_listing_page']))
 audit=dict(schema_version=1,audited_on='2026-12-20',source_revision=info['source_revision'],public_bundle_sha256=sha(bundle_path),registry_sha256=sha(registry_path),catalog_sha256=sha(catalog/'files.csv'),provenance_sha256=sha(catalog/'provenance.csv'),catalog_summary_sha256=sha(catalog/'catalog.json'),catalog_last_observed_at=max(r['observed_at'] for r in provenance),scope='Offline audit of pinned published data and historical observed dataset/URL pairs; no fresh DOJ availability or remote R2 inventory audit.',published_pdfs=225,published_pages=2992,observed_url_pairs=24447,observed_pdf_url_pairs=23980,remaining_observed_pdf_url_pairs=len(pdfs)-225,other_observed_format_url_pairs=len(observed)-len(pdfs),current_release_total=None,date_status_counts=bundle['overview']['date_status_counts'],phase_02=dict(selection_sha256=sha(parent),selected=25,acquired_integrated=25,primary_date_reviewed=25),active_local_pilot_bytes=sum(p.stat().st_size for p in (ROOT/'data/pilot').rglob('*') if p.is_file()),datasets=dataset_rows)
 OUT.mkdir(parents=True,exist_ok=True);write(OUT/'coverage-audit.json',audit)
 plan=dict(schema_version=1,planned_on='2026-12-20',status='planned_not_downloaded',source_revision=info['source_revision'],source_catalog='data/catalog/2026-11-07/files.csv',source_catalog_sha256=sha(catalog/'files.csv'),source_provenance_sha256=sha(catalog/'provenance.csv'),coverage_audit_sha256=sha(OUT/'coverage-audit.json'),excluded_processed_urls=225,exclusion_selection_sha256={p.relative_to(ROOT).as_posix():sha(p) for p in selections},registry_sha256=sha(registry_path),method='Five evenly spaced positions in each remaining observed PDF pool for datasets 8-12. Deterministic non-random coverage sample, not representative; no topic, size, date or identity inferred from IDs. Historical provenance retained; normal-browser availability check required at acquisition.',limits=dict(max_file_bytes=64*1024**2,max_wave_bytes=128*1024**2,max_expansion_bytes=512*1024**2,extraction_timeout_seconds_per_file=120,active_evidence_cache_limit_bytes=2*1024**3,min_free_disk_bytes=1024**3,paid_ocr=False,live_ai=False),first_wave=dict(dataset=11,files=5,reason='Prior dataset 11 additions had small source-page workloads and correspondence candidates; workload signal only, not a content or size prediction. Reassess after each five-file wave.'),catalog_limits='Historical 24,447 observed dataset/URL pairs, including 23,980 PDF pairs; not unique content or full current release. Datasets 9/10/11 next unobserved listing page is 61. No URLs inferred from numeric ranges.',coverage=[c for c in coverage if c['dataset'] in (8,9,10,11,12)],files=selected)
 write(OUT/'selection.json',plan)
 write(OUT/'first-wave.json',dict(schema_version=1,status='planned_not_downloaded',parent_selection=(OUT/'selection.json').relative_to(ROOT).as_posix(),parent_selection_sha256=sha(OUT/'selection.json'),dataset=11,files=[r for r in selected if r['dataset']==11]))
 print('PASS audit totals, registry evidence pins, phase-02 completion, 225 exclusion URLs, 25 new distinct provenance-backed URLs and five first-wave parent rows. No network/downloads.')
 for r in dataset_rows:print(r['dataset'],r['observed_pdf_url_pairs'],r['published_pdfs'],r['published_pages'],r['date_status_counts'])
 print('First wave:',[r['file_id'] for r in selected if r['dataset']==11])
if __name__=='__main__':main()
