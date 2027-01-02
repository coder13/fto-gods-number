"""Separate indexed Luna receipts from genuinely additional frozen-panel states."""
from pathlib import Path
import gzip,hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(HERE.parent/'residual23'),str(ROOT/'lower/h200')]
from finalize import canonical,body_actions
from model import corner_tree,play,frames
from extend23 import check
from extend_gaps import transform
from neighbor_seeds import ACTIONS
def sha(s):return hashlib.sha256(s).hexdigest()
def main():
    p=HERE.parent/'residual23'
    rows=[l.split() for l in (ROOT/'lower/h200/results/global-return-gaps.tsv').read_text().splitlines()]
    corners=sorted(corner_tree())
    panels={}
    for name in ('targets.tsv','fresh/targets.tsv','independent/targets.tsv'):
        panels[name]={canonical(bytes.fromhex(s)) for _,s in (l.split() for l in (p/name).read_text().splitlines())}
    from prepare import table
    body=table('bodies.tsv')[6576]
    indexed={bytes.fromhex(l) for l in gzip.decompress((p/'local-indexed.tsv.gz').read_bytes()).decode().splitlines()}
    global_keys=set(json.loads(gzip.decompress((p/'fresh/target11-manifest.json.gz').read_bytes()))['universe'])
    bundle=json.loads((p/'local-bundle-manifest.json').read_text())
    bundle_bodies={body_actions(bytes.fromhex(v['body']))[0] for v in bundle.values()}
    legal_corners=set(corner_tree())
    seen=set();result={}
    for n in (49,50,51):
        entries=[]
        for l in (HERE.parent/f'round{n}_hits.tsv').read_text().splitlines():
            r,i,w=l.split();r,i=int(r),int(i)
            assert str(i) in rows[r][3:]
            s=corners[i]+bytes.fromhex(rows[r][0]);v=tuple(int(c,16) for c in w)
            assert len(v)<=23 and play(s,v) in frames
            check(s,v)
            key=canonical(s)
            assert key not in seen;seen.add(key)
            entries.append(dict(row=r,corner=i,panel_overlap=[k for k,x in panels.items() if key in x],
                body6576=key[24:]==body, frozen_index=key in indexed,
                frozen_bundle=key[24:] in bundle_bodies and key[:24] in legal_corners,
                frozen_global=sha(min(transform(s,p,c) for p,c in ACTIONS)) in global_keys, length=len(v)))
        result[str(n)]=entries
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
