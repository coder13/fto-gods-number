"""Screen six B controls against pinned existing witness banks under all paired actions."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
H=HERE.parents[1]
sys.path.insert(0,str(H))
from model import group_actions,step,play,solved,undo
from single_target import read_case,check_solution
from six_mixed_witnesses import rename_back
from global_checker_route import A,End
from global_checker_guard_slice_seeds import S
ROOT=H.parents[1]
REVIEW=ROOT/'docs/review'
COORD=Path('data/coordinator')

def digest(p):return sha256(p.read_bytes()).hexdigest()
def main():
    cases={}
    for p in sorted((HERE/'cases').glob('*.tsv')):
        name,x,w,_=read_case(p);cases[name]=(p,x)
    assert len(cases)==6
    images={}
    for name,(p,x) in cases.items():
        for pos,col in group_actions():
            y=step(col,step(x,pos))
            images.setdefault(y,[]).append((name,pos))
    found={};counts={};inputs={}
    def add(x,w):
        if len(w)>21 or x not in images:return
        for name,p in images[x]:
            if name not in found or len(w)<found[name]['turns']:
                found[name]=check_solution(cases[name][0],rename_back(p,w),21)
    banks=[H/'results/global-checker-guard-slice-witnesses.tsv.gz',
        HERE.parent/'boundary1/subsequence-witnesses.tsv.gz',
        HERE.parent/'boundary1/subsequence-extended-witnesses.tsv.gz']
    for p in banks:
        n=hit=0
        with gzip.open(p,'rt') as f:
            for l in f:
                _,x,w=l.split();x=bytes.fromhex(x);n+=1
                if x in images:hit+=1;add(x,[int(c,16) for c in w])
        counts[str(p.relative_to(H))]=dict(rows=n,hits=hit);inputs[str(p.relative_to(H))]=digest(p)
    for p in (H/'results/single-target/answers.tsv',H/'results/single-target-peaks/answers.tsv'):
        n=hit=0
        for l in p.read_text().splitlines():
            _,x,w=l.split();x=bytes.fromhex(x);n+=1
            if x in images:hit+=1;add(x,[int(c,16) for c in w])
        counts[str(p.relative_to(H))]=dict(rows=n,hits=hit);inputs[str(p.relative_to(H))]=digest(p)
    p=COORD/'verified-witnesses.json'
    rows=json.loads(p.read_text());hit=0
    for r in rows:
        x=bytes.fromhex(r['state'])
        if x in images:hit+=1;add(x,[int(c,16) for c in r['word']])
    counts['coordinator/verified-witnesses.json']=dict(rows=len(rows),hits=hit)
    inputs['coordinator/verified-witnesses.json']=digest(p)
    manifest=json.loads((H/'center-fibers-audit/four-run-body-panel-manifest.json').read_text())
    bodies={(r['slice'],r['sample']):bytes.fromhex(r['body']) for r in manifest['bodies']}
    corners=sorted(step(solved,p)[:24] for p in End(A).core)
    for p,compressed in ((REVIEW/'panel/witnesses.tsv.gz',True),(REVIEW/'followup/improved-pullbacks.tsv',False)):
        n=hit=0
        with (gzip.open(p,'rt') if compressed else p.open()) as f:
            for l in f:
                b,i,w=l.split();s,t=map(int,b.split('/'));x=corners[int(i)]+bodies[s,t];n+=1
                if x in images:hit+=1;add(x,[int(c,16) for c in w])
        counts['review/'+p.name]=dict(rows=n,hits=hit);inputs['review/'+p.name]=digest(p)
    return dict(targets=sorted(cases),found=found,counts=counts,inputs=inputs,
        scope='Exact full-state equality after all paired actions; only named inventories and ≤21 words. No hit is not an exclusion.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
