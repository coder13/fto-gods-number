"""Audit/query the frozen free-orbit transfer masks and recipes."""
import argparse,gzip,hashlib,json
from collections import defaultdict
from pathlib import Path
from random import Random
from global_checker_route import A,B,End
from global_checker_guard_slice_seeds import S
from global_checker_five_run_join import Transport,action
from global_checker_interleaved_fiber import inv,mul
from model import solved,step,play,undo
from extend23 import check

D=Path(__file__).resolve().parent/'results'

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--word',nargs=3,type=int,metavar=('K','T','BUDGET'))
    args=ap.parse_args()
    info=json.loads((D/'global-checker-six-orbit-exact.json').read_text())
    src=json.loads((D/(info['source']+'.json')).read_text())
    for file,sha in ((info['mask_file'],info['mask_sha256']),
                     (info['recipe_file'],info['recipe_sha256'])):
        with gzip.open(D/file,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()==sha
    masks={}
    with gzip.open(D/info['mask_file'],'rt') as f:
        for line in f:
            k,u,v=line.split();k=int(k)
            assert 0<=k<11520 and k not in masks
            masks[k]={21:int(u,16),23:int(v,16)}
            assert masks[k][21]&~masks[k][23]==0
    for d in (21,23):
        assert sum(m[d].bit_count() for m in masks.values())==info['budgets'][str(d)]['states']
    a,b=End(A),End(B);tb=Transport(b,S[1])
    rep=bytes.fromhex(info['orbit_representative'])
    oid,t0=tb.which[rep]
    assert oid==info['orbit'] and t0==bytes(range(12)) and len(tb.stab[oid])==1
    ac=[p[:24] for p in a.core];bc=[p[:24] for p in b.core]
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    recipes=defaultdict(list);nr=0
    with gzip.open(D/info['recipe_file'],'rt') as f:
        for line in f:
            k,z,n,cost,key=json.loads(line);ti,*cs=key;ts=src['tuples'][ti]
            p=bytes(range(60));price=0
            for j,(c,t) in enumerate(zip(cs,ts)):
                end=(a,b)[j%2]
                p=mul(mul(p,end.core[c]),end.trit[t])
                price+=end.depth[81*c+t]
            p=mul(p,b.trit[ts[5]])
            x=step(solved,p)
            assert price==cost and ts[5]==n and x[24:36].hex()==src['edge']
            assert enc(x,0).hex()==src['fixed_palette']
            o,tz=tb.which[enc(x,1)]
            assert o==oid and tb.index[tz]==z
            assert mul(ac[k],bc[z])==p[:24]
            recipes[k].append((z,n,cost,key));nr+=1
    def witness(k,t,d):
        assert 0<=k<11520 and 0<=t<11520 and d in (21,23)
        best=None
        for z,n,cost,key in recipes.get(k,()):
            last=tb.index[mul(inv(tb.core[z]),tb.core[t])]
            price=cost+b.depth[81*last+n]
            if price<=d and (best is None or price<best[0]):
                best=(price,last,n,key)
        return best
    def replay(k,t,d):
        w=witness(k,t,d);assert w is not None
        price,last,n,key=w;ti,*cs=key;ts=src['tuples'][ti]
        word=[]
        for j,(c,tr) in enumerate(zip(cs,ts)):
            word+=(a,b)[j%2].path(81*c+tr)
        word+=b.path(81*last+n)
        x=play(solved,word)
        assert len(word)==price and x[24:36].hex()==src['edge']
        assert enc(x,0).hex()==src['fixed_palette']
        assert enc(x,1)==action(rep,tb.core[t])
        assert x[:24]==step(solved[:24],mul(ac[k],bc[t]))
        check(x,undo(word),d)
        return ''.join(format(m,'x') for m in undo(word))
    if args.word:
        k,t,d=args.word
        assert bool((masks.get(k,{}).get(d,0)>>t)&1)==bool(witness(k,t,d))
        print(replay(k,t,d) if witness(k,t,d) else 'Uncovered by recorded recipes')
        return
    rng=Random(231232);checks=0;positive=[]
    for _ in range(512):
        k=rng.randrange(11520);t=rng.randrange(11520)
        for d in (21,23):
            bit=(masks.get(k,{}).get(d,0)>>t)&1
            assert bool(bit)==bool(witness(k,t,d));checks+=1
    for k,m in masks.items():
        if m[23]:positive.append((k,m[23]))
    for k,m in rng.sample(positive,min(32,len(positive))):
        bits=[i for i in range(11520) if (m>>i)&1]
        replay(k,rng.choice(bits),23)
    print(json.dumps(dict(recipes_verified=nr,mask_membership_checks=checks,
                          dual_replays=min(32,len(positive)),
                          scope='Frozen free orbit, recorded recipes only.'),indent=2))
if __name__=='__main__':main()
