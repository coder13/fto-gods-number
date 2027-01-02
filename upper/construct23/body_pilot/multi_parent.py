"""Combine charged one-turn entrances from the predeclared adjacent parents."""
import argparse,gzip,hashlib,json,sys,time
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_seeds import ACTIONS
from neighbor_transfer import ball,body_image,simplify_any
from extend_gaps import transform
from extend23 import check

def sha(b):return hashlib.sha256(b).hexdigest()
def main(out, only=None, depth=5):
    start=time.monotonic()
    plan=json.loads((HERE/'multi-parent-plan.json').read_text())
    manifest=HERE.parent/'residual23/local-bundle-manifest.json'
    assert sha(manifest.read_bytes())==plan['manifest_sha256']
    bank=json.loads(manifest.read_text())
    target=bytes.fromhex(plan['target_body'])
    out.mkdir(parents=True,exist_ok=False)
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    paths=ball(depth) if depth else {};found={};yield_by_parent={};source_rows=0
    parents=plan['parents'] if only is None else [only]
    assert all(r in plan['parents'] for r in parents)
    for row in parents:
        rec=bank[row];body=bytes.fromhex(rec['body'])
        raw=gzip.decompress((HERE.parent/'families/bundle'/f'{row}.txt.gz').read_bytes())
        assert sha(raw)==rec['ledger_sha256']
        lines=raw.decode().splitlines()
        assert lines[0]==f'FTO1 {body.hex()}' and len(lines)==11521
        maps=[]
        for m in range(16):
            b=play(bytes(24)+body,(m,))[24:]
            for p,c in ACTIONS:
                if body_image(b,p,c)!=target:continue
                inv=bytes(p.index(j) for j in identity)
                rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
                maps.append((m,p,c,rename))
        assert maps
        hits=set()
        for i,(corner,w) in enumerate(zip(corners,lines[1:],strict=True)):
            word=tuple(int(c,16) for c in w) if w!='-' else ()
            s=corner+body
            assert len(word)<=23 and play(s,word) in frames
            check(s,word);source_rows+=1
            for m,p,c,rename in maps:
                v=simplify_any(m,word)
                if v is None:
                    for k in range(2,min(depth,len(word))+1):
                        u=paths.get(play(identity,(m^8,)+word[:k]))
                        if u is not None and len(u)<=k:
                            v=u+word[k:];break
                if v is None:continue
                t=transform(play(s,(m,)),p,c)
                assert t[24:]==target and t[:24] in ci
                sol=tuple(rename[x] for x in v)
                assert len(sol)<=23 and play(t,sol) in frames
                j=ci[t[:24]];hits.add(j)
                if j not in found or (len(sol),sol)<(len(found[j][0]),found[j][0]):
                    found[j]=(sol,row,i,m)
        yield_by_parent[row]=len(hits)
        print('parent',row,'hits',len(hits),'union',len(found),flush=True)
    with (out/'words.tsv').open('w') as f,(out/'provenance.tsv').open('w') as g:
        for j,(w,row,i,m) in sorted(found.items()):
            check(corners[j]+target,w)
            print(j,''.join(format(x,'x') for x in w) or '-',sep='\t',file=f)
            print(j,row,i,m,sep='\t',file=g)
    (out/'selection.json').write_text(json.dumps(dict(selected_body=target.hex(),
        plan_sha256=sha((HERE/'multi-parent-plan.json').read_bytes())),indent=2)+'\n')
    result=dict(covered=len(found),unknown=11520-len(found),source_rows=source_rows,
        parents=len(parents),prefix_depth=depth,per_parent_hits=yield_by_parent,
        seconds=round(time.monotonic()-start,3),
        scope='Geometry-selected adjacent parents; cached source generation excluded. No direct search.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--parent');p.add_argument('--depth',type=int,default=5)
    a=p.parse_args();assert 0<=a.depth<=5;main(a.out.resolve(),a.parent,a.depth)
