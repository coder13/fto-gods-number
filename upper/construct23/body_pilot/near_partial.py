"""Publish only replayed positive receipts from an interrupted indexed pilot."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOP=HERE.parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(TOP/'residual23'),str(TOP),str(ROOT/'lower/h200')]
from model import corner_tree,play,frames
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main(n):
    p=HERE/f'near-wave{n}';plan=json.loads((p/'plan.json').read_text())
    assert sha((p/'targets.tsv').read_bytes())==plan['targets_sha256']
    targets=dict(l.split() for l in (p/'targets.tsv').read_text().splitlines())
    words={}
    for f in [p/'prefill.tsv',*sorted(p.glob('direct-*s.tsv'))]:
        if not f.exists():continue
        for l in f.read_text().splitlines():
            k,w=l.split();assert k in targets
            s=bytes.fromhex(targets[k]);v=tuple(int(c,16) for c in w)
            assert sha(s)==k and len(v)<=23 and play(s,v) in frames
            check(s,v)
            if k not in words or len(w)<len(words[k]):words[k]=w
    corners=sorted(corner_tree());rows=[]
    for rec in plan['rows']:
        b=bytes.fromhex(rec['body'])
        for i in rec['pending']:
            k=sha(corners[i]+b)
            if k in words:rows.append((rec['row'],i,words[k]))
    assert len(rows)==len(words)
    out=TOP/f'round{n}_hits.tsv'
    text=''.join(f'{r}\t{i}\t{w}\n' for r,i,w in sorted(rows))
    if out.exists():assert out.read_text()==text
    else:out.write_text(text)
    result=dict(targets=len(targets),verified=len(words),unresolved=len(targets)-len(words),
        touched_rows=len({r for r,_,_ in rows}),scope='Partial positive receipts only. Unresolved targets have no distance exclusion.')
    (p/'partial-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main(int(sys.argv[1]))
