"""Check every paid-pair ledger key and its retained price witnesses."""
import gzip,hashlib,json
from collections import Counter
from functools import lru_cache
from time import monotonic
from global_checker_paid_pair_verify import Reader,act
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from model import frames,play,step

def main():
    start=monotonic();r=Reader();a,b=r.a,r.b
    bc=r.bc;bi=r.bi
    bct=[inv(proj(p,S[1])) for p in b.core]
    bad=[[tuple(c for c in range(11520) if b.depth[81*c+t]>d)
          for d in range(12)] for t in range(81)]
    @lru_cache(None)
    def anchor(fi,w):
        x=play(frames[fi],[int(c,16) for c in w])
        return x,bc[b.visible[x[:24]]]
    counts=Counter();digest=hashlib.sha256()
    with gzip.open(ROOT/'results/global-checker-paid-pair-d1-all.jsonl.gz','rb') as f:
        for line in f:
            digest.update(line)
            sid,h,recs,missing=json.loads(line);key=bytes.fromhex(h)
            excluded=None
            for fi,w,ca,ta,tb in recs:
                x,gf=anchor(fi,w)
                p=step(step(step(x,a.core[ca]),a.trit[ta]),b.trit[tb])
                assert bytes(p[i] for i in S[0])==r.targets[sid]
                g0=mul(gf,a.core[ca][:24]);g0i=bi[g0]
                assert p[24:36]+act(bytes(p[i] for i in S[1]),bct[g0i])==key
                rem=min(11,21-len(w)-a.depth[81*ca+ta])
                if excluded is None:
                    excluded={bi[mul(g0,bc[c])] for c in bad[tb][rem]}
                elif excluded:
                    gi=inv(g0)
                    excluded={g for g in excluded if b.depth[81*bi[mul(gi,bc[g])]+tb]>rem}
                counts['records']+=1
            assert excluded==set(missing)
            counts['keys']+=1;counts['missing21']+=len(missing)
    expected=json.loads((ROOT/'results/global-checker-paid-pair-d1-all.json').read_text())
    assert digest.hexdigest()==expected['ledger_sha256']
    assert counts['keys']*11520==expected['states23']
    assert counts['keys']*11520-counts['missing21']==expected['states21']
    result=dict(counts=counts,sha256=digest.hexdigest(),seconds=round(monotonic()-start,3),
        scope='Every retained key and its exact price intersection checked using full-site '
              'permutations. Exhaustiveness of candidate discovery remains a producer premise.')
    (ROOT/'results/global-checker-paid-pair-ledger-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
