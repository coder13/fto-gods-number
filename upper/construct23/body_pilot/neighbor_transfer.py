"""Transfer a complete body's witnesses to one hash-selected adjacent body.

Selection depends only on body geometry, before inspecting witness lengths.
This is a biased neighbor experiment, not an independent uniform sample.
"""
from pathlib import Path
from collections import Counter
from operator import itemgetter
import gzip,hashlib,json,sys,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent),str(ROOT/'lower/h200')]
from model import moves,identity,step,play,frames,corner_tree
from neighbor_seeds import ACTIONS,COMMUTES
from extend_gaps import transform
from extend23 import check
from prepare import table

def sha(s):return hashlib.sha256(s).hexdigest()
def read(p):return dict(l.split() for l in p.read_text().splitlines())
def body_image(b,p,c):
    return bytes(c[b[j-24]] for j in p[24:])
def simplify_any(m,w):
    if len(w)<=22:return (m^8,)+w
    # Slide the incoming turn past the commuting prefix and combine.
    for j,x in enumerate(w):
        if x%8==m%8:
            return w[:j]+(() if x==m else (m,))+w[j+1:]
        if not COMMUTES[m^8][x]:break
    return None

def ball(depth):
    paths={identity:()}
    layer=[identity]
    for _ in range(depth):
        nxt=[]
        for p in layer:
            word=paths[p]
            for m,q in enumerate(moves):
                if word and word[-1]%8==m%8:continue
                t=step(p,q)
                if t not in paths:
                    paths[t]=word+(m,);nxt.append(t)
        layer=nxt
    return paths

def main(out,depth=0,rank=0):
    start=time.monotonic()
    out.mkdir(parents=True,exist_ok=False)
    folder=HERE/'body6576'
    body=table('bodies.tsv')[6576]
    # Freeze selection without reading any solutions.
    options={}
    for m in range(16):
        b=play(bytes(24)+body,(m,))[24:]
        k=min(body_image(b,p,c) for p,c in ACTIONS)
        if k not in options:options[k]=(m,b)
    original=min(body_image(body,p,c) for p,c in ACTIONS)
    options.pop(original,None)
    key=sorted(options,key=lambda b:sha(b'body-neighbor-v1:'+b))[rank]
    chosen_move,chosen=options[key]
    maps=[]
    for m in range(16):
        b=play(bytes(24)+body,(m,))[24:]
        for a,(p,c) in enumerate(ACTIONS):
            if body_image(b,p,c)==chosen:
                inv=bytes(p.index(j) for j in identity)
                rename=tuple(moves.index(step(inv,step(q,p))) for q in moves)
                maps.append((m,a,p,c,rename))
    assert maps
    plan=dict(source_body_sha256=sha(body),selected_body=chosen.hex(),selection_move=chosen_move,selection_rank=rank,
              eligible_body_orbits=len(options),transports=len(maps),
              selection='minimum SHA256(body-neighbor-v1: || canonical body) over non-source one-turn neighbors')
    (out/'selection.json').write_text(json.dumps(plan,indent=2)+'\n')
    paths=ball(depth) if depth else None
    targets=read(folder/'targets.tsv')
    words={}
    for name in ('reused.tsv','words.tsv','retry15.tsv','retry90.tsv','retry300.tsv'):
        bank=read(folder/name);assert not words.keys()&bank.keys();words.update(bank)
    assert targets.keys()==words.keys() and len(words)==11520
    corners=sorted(corner_tree());ci={c:i for i,c in enumerate(corners)}
    found={};offered=Counter()
    for k,w in words.items():
        s=bytes.fromhex(targets[k]);word=tuple(int(x,16) for x in w)
        assert s[24:]==body and play(s,word) in frames
        for m,a,p,c,rename in maps:
            sol=simplify_any(m,word)
            if sol is None and paths is not None:
                for k in range(2,min(depth,len(word))+1):
                    v=paths.get(play(identity,(m^8,)+word[:k]))
                    if v is not None and len(v)<=k:
                        sol=v+word[k:];break
            if sol is None:continue
            t=transform(play(s,(m,)),p,c)
            assert t[24:]==chosen and t[:24] in ci
            v=tuple(rename[x] for x in sol)
            assert len(v)<=23 and play(t,v) in frames
            offered['valid_offers']+=1
            i=ci[t[:24]]
            if i not in found or (len(v),v)<(len(found[i][0]),found[i][0]):
                found[i]=(v,k,m,a)
    with (out/'words.tsv').open('w') as f,(out/'provenance.tsv').open('w') as g:
        for i,(w,k,m,a) in sorted(found.items()):
            s=corners[i]+chosen
            check(s,w)
            print(i,''.join(format(x,'x') for x in w),sep='\t',file=f)
            print(i,k,m,a,sha(s),sep='\t',file=g)
    result=dict(prefix_ball_depth=depth,prefix_ball_states=len(paths) if paths else 0,source_rows=len(words),target_corners=11520,covered=len(found),
        missing=11520-len(found),valid_offers=offered['valid_offers'],
        lengths=dict(sorted(Counter(len(v[0]) for v in found.values()).items())),
        seconds=round(time.monotonic()-start,3),
        scope='Incremental transfer only, excludes source-body construction; no complete-family credit unless all corners covered.')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),int(sys.argv[2]) if len(sys.argv)>2 else 0,int(sys.argv[3]) if len(sys.argv)>3 else 0)
