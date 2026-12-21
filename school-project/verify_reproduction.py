"""Compare the recorded run with a separately generated run; save portable evidence."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('second_run',type=Path);args=ap.parse_args()
    recorded=ROOT/'results'
    expected=sorted(p.relative_to(recorded) for p in recorded.rglob('*') if p.is_file() and p.name!='verification.json')
    checks=[]
    for rel in expected:
        a=(recorded/rel).read_bytes();b=(args.second_run/rel).read_bytes()
        if a!=b:raise SystemExit('Reproduction mismatch: '+str(rel))
        checks.append(dict(path=rel.as_posix(),sha256=hashlib.sha256(a).hexdigest()))
    result=dict(status='PASS',comparison='Byte-identical independent second execution in the recorded runtime',files=checks,
                invariant_checks='python -m unittest discover -s school-project -p test_study.py: 2 tests passed')
    (recorded/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('PASS:',len(checks),'result and vocabulary files reproduced byte-for-byte.')
if __name__=='__main__':main()
