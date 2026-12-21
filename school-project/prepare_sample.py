"""Prepare a frozen purposive opening-page review queue, not automatic target labels."""
import csv,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CORRESPONDENCE=['EFTA00005707','EFTA00009823','EFTA00009865','EFTA00019484','EFTA00027912','EFTA00039023','EFTA00039419','EFTA00064578','EFTA00072577','EFTA00082132','EFTA00085769','EFTA02212883','EFTA02212946','EFTA02213471','EFTA02215611','EFTA02218452','EFTA02731477','EFTA02731484','EFTA02731593','EFTA02731646','EFTA02731729']
def main():
    if (ROOT/'data/labeled-pages.csv').exists():
        raise SystemExit('A reviewed sample exists; refusing to overwrite the annotation queue.')
    b=json.loads((ROOT/'private/pilot-snapshot.json').read_text(encoding='utf-8'));inventory=list(csv.DictReader((ROOT/'data/corpus-inventory.csv').open(encoding='utf-8')))
    groups={c:[r['file_id'] for r in inventory if r['text_readiness']=='text_adequate' and r['candidate_label']==c] for c in ['legal','financial']}
    groups['legal']=[i for i in groups['legal'] if i not in ['EFTA00039153','EFTA02858497']];groups['correspondence']=CORRESPONDENCE
    selected=[]
    for c,ids in groups.items():
        for fid in ids:
            d=b['documents'][fid];selected.append(dict(file_id=fid,suggested_label=c,pdf_page=1,gold_label='',group_id='',reviewer='',rationale=''))
    with (ROOT/'data/review-queue.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    sys.path.insert(0,str(ROOT.parent));from viewer.server import PILOT,load_expansions,load
    base=PILOT;downloads={r['file_id']:(base/r['local_path']) for r in load(base/'downloads.json')['files'] if r.get('local_path')}
    for m,item,ex,pdf in load_expansions()[0]:downloads[m['file_id']]=pdf
    import pypdfium2 as pdfium
    from PIL import Image,ImageDraw
    out=ROOT/'private/source-review';out.mkdir(exist_ok=True)
    for start in range(0,len(selected),4):
        sheet=Image.new('RGB',(1720,2280),'#ddd')
        for i,r in enumerate(selected[start:start+4]):
            d=pdfium.PdfDocument(downloads[r['file_id']]);im=d[0].render(scale=1.7).to_pil().convert('RGB');im.thumbnail((850,1100));x=(i%2)*860;y=(i//2)*1140;sheet.paste(im,(x+(860-im.width)//2,y+30));ImageDraw.Draw(sheet).text((x+5,y+5),r['file_id']+' candidate '+r['suggested_label'],fill='black')
        sheet.save(out/f'sheet-{start//4+1:02d}.png')
    print('Prepared',len(selected),'unlabeled source-review entries and',((len(selected)+3)//4),'private contact sheets.')
    for r in selected:
        if r['suggested_label']=='correspondence':print(r['file_id'],repr(b['documents'][r['file_id']]['pages'][0]['text'][:220]))
if __name__=='__main__':main()
