"""Independent direct-core checks of the diagonal quotient counts."""
import argparse,gzip,hashlib,json
from collections import defaultdict
from pathlib import Path
from random import Random
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_adaptive_stripe import action
from model import solved,step,play,undo
from extend23 import check
D=Path(__file__).resolve().parent/'results'

def pack(q):return sum(v<<(2*i) for i,v in enumerate(q))
def unpack(k):return bytes((k>>(2*i))&3 for i in range(12))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--word',nargs=3,type=int,metavar=('Q','G','BUDGET'))
    args=ap.parse_args()
    info=json.loads((D/'global-checker-six-diagonal.json').read_text())
    src=json.loads((D/(info['source']+'.json')).read_text())
    with gzip.open(D/info['counts_file'],'rb') as f:raw=f.read()
    assert hashlib.sha256(raw).hexdigest()==info['counts_sha256']
    counts={q:(u,v) for q,u,v in (map(int,l.split()) for l in raw.splitlines())}
    for i,d in enumerate((21,23)):
        assert sum(v[i] for v in counts.values())==info['budgets'][str(d)]['states']
        assert sum(v[i]==11520 for v in counts.values())==info['budgets'][str(d)]['complete_normalized_palettes']
    a,b=End(A),End(B)
    bc=[p[:24] for p in b.core];bp=[proj(p,S[1]) for p in b.core]
    bi={p:i for i,p in enumerate(bc)}
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    prefixes=set();h=hashlib.sha256()
    with gzip.open(D/(info['source']+'.tsv.gz'),'rb') as f:
        for line in f:
            h.update(line);qi,ci,d,ti,*cs=map(int,line.split());prefixes.add((ti,*cs[:5]))
    assert h.hexdigest()==info['source_sha256']
    recipes=defaultdict(dict)
    for key in sorted(prefixes):
        ti,*cs=key
        assert 0<=ti<len(src['tuples']),(key,len(src['tuples']))
        ts=src['tuples'][ti];p=bytes(range(60));cost=0
        for j,(c,t) in enumerate(zip(cs,ts)):
            e=(a,b)[j%2];p=mul(p,mul(e.core[c],e.trit[t]));cost+=e.depth[81*c+t]
        p=mul(p,b.trit[ts[5]])
        x=step(solved,p)
        assert x[24:36].hex()==src['edge'] and enc(x,0).hex()==src['fixed_palette']
        P=bi[p[:24]];q=pack(action(enc(x,1),inv(bp[P])));n=ts[5]
        old=recipes[q].get((P,n))
        if old is None or cost<old[0]:recipes[q][P,n]=(cost,key)
    def witness(q,g,d):
        assert 0<=g<11520 and d in (21,23)
        best=None
        for (P,n),(cost,key) in recipes.get(q,{}).items():
            last=bi[mul(inv(bc[P]),bc[g])]
            price=cost+b.depth[81*last+n]
            if price<=d and (best is None or price<best[0]):best=price,last,n,key
        return best
    def replay(q,g,d):
        w=witness(q,g,d);assert w
        price,last,n,key=w;ti,*cs=key;ts=src['tuples'][ti];word=[]
        for j,(c,t) in enumerate(zip(cs,ts)):word+=(a,b)[j%2].path(81*c+t)
        word+=b.path(81*last+n)
        x=play(solved,word)
        assert len(word)==price and x[24:36].hex()==src['edge']
        assert enc(x,0).hex()==src['fixed_palette']
        assert x[:24]==step(solved[:24],bc[g])
        assert pack(action(enc(x,1),inv(bp[g])))==q
        check(x,undo(word),d)
        return ''.join(format(m,'x') for m in undo(word))
    if args.word:
        q,g,d=args.word
        print(replay(q,g,d) if witness(q,g,d) else 'Uncovered by recorded recipes')
        return
    rng=Random(87231)
    full=[q for q,v in counts.items() if v[1]==11520]
    partial=[q for q,v in counts.items() if 0<v[1]<11520]
    selected=rng.sample(full,min(8,len(full)))+rng.sample(partial,min(16,len(partial)))
    # Include quotient palettes with a nontrivial center stabilizer.
    from global_checker_five_run_join import Transport
    tr=Transport(b,S[1])
    nonfree=[q for q in counts if len(tr.stab[tr.which[unpack(q)][0]])>1]
    selected+=rng.sample(nonfree,min(8,len(nonfree)))
    for q in selected:
        masks={21:set(),23:set()}
        for (P,n),(cost,key) in recipes[q].items():
            for last in range(11520):
                price=cost+b.depth[81*last+n]
                if price>23:continue
                g=bi[mul(bc[P],bc[last])]
                masks[23].add(g)
                if price<=21:masks[21].add(g)
        assert tuple(len(masks[d]) for d in (21,23))==counts[q]
        replay(q,rng.choice(sorted(masks[23])),23)
    print(json.dumps(dict(quotient_buckets_directly_checked=len(selected),
        nonfree_buckets_available=len(nonfree),dual_replays=len(selected),
        source_prefixes=len(prefixes),scope='Recorded prefix quotient only.'),indent=2))
if __name__=='__main__':main()
