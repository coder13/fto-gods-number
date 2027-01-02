"""Reuse existing 23-turn receipts for the selected non-inventoried body."""
import hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(HERE.parent/'residual23'),str(ROOT/'lower/h200')]
from model import corner_tree,frames,play
from neighbor_seeds import ACTIONS
from extend_gaps import transform
from extend23 import rename,check
from short_receipts import receipts

def main():
    tick=time.monotonic()
    folder=HERE/'original-two-target'
    b=bytes.fromhex(json.loads((folder/'selection.json').read_text())['selected_body'])
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    known={int(l.split()[0]) for l in (folder/'words.tsv').read_text().splitlines()}
    missing=set(range(11520))-known
    # All orientations of this body, for a cheap rejection before full transport.
    images={bytes(c[b[j-24]] for j in p[24:]) for p,c in ACTIONS}
    found={}
    def take(s,w,origin):
        if s[24:] not in images:return
        for a,(p,c) in enumerate(ACTIONS):
            t=transform(s,p,c)
            if t[24:]!=b:continue
            i=ci[t[:24]]
            if i not in missing or i in found:continue
            v=tuple(rename(p,w))
            assert len(v)<=23 and play(t,v) in frames
            check(t,v);found[i]=(v,origin,a)
    for s,w in receipts():take(s,w,'global-individual')
    rows=[bytes.fromhex(l.split()[0]) for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    relevant={i for i,x in enumerate(rows) if x in images}
    for path in sorted(HERE.parent.glob('*.tsv')):
        if path.name not in ('wave_direct.tsv','wave_gaps.tsv','extend_gaps.tsv') and not path.name.endswith('_hits.tsv'):continue
        for line in path.open():
            r,i,w=line.split()[:3];r=int(r);i=int(i)
            if r in relevant:take(corners[i]+rows[r],tuple(int(x,16) for x in w),path.name)
    out=HERE/'original-two-receipts.tsv'
    with out.open('w') as f:
        for i,(w,origin,a) in sorted(found.items()):
            print(i,''.join(format(x,'x') for x in w) or '-',origin,a,sep='\t',file=f)
    result=dict(initial=len(missing),added=len(found),remaining=len(missing)-len(found),
        matching_gap_rows=sorted(relevant),seconds=round(time.monotonic()-tick,3),
        scope='Existing individual and indexed receipts only; no complete-body claim.')
    (HERE/'original-two-receipts.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
