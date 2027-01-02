"""Independent low-price audit of the frozen short-triple palette gate."""
from collections import Counter
from hashlib import sha256
import gzip,json
from global_checker_short_triple_inventory import ROOT,inputs,ball,A,B,S
from global_checker_stripe_residual_gate import rank
from model import play,undo

def main():
    frame,_,_=inputs()
    sites=S[0];colors=tuple(sorted({frame[i] for i in sites}))
    path=ROOT/'results/global-checker-short-triple-palette.tsv.gz'
    meta=json.loads((ROOT/'results/global-checker-short-triple-palette.json').read_text())
    raw=gzip.decompress(path.read_bytes())
    assert sha256(raw).hexdigest()==meta['masks_sha256']
    prices={}
    for line in raw.decode().splitlines():
        r,n,w=line.split();r,n=int(r),int(n)
        assert r not in prices
        prices[r]=n
    # Independently enumerate literal short words through four turns.
    # No native tuple bank or native palette transitions are used here.
    small=[ball(s,2) for s in (A,B)]
    found={}
    tuples=0
    for side in (0,1):
        for a,u in small[side].items():
          if not u:continue
          for b,v in small[1-side].items():
            if not v:continue
            for c,w in small[side].items():
              if not w or len(u)+len(v)+len(w)>4:continue
              # The outer words of a total-cost-four triple have length ≤2.
              if len(u)+len(w)>5 or len(v)>2:continue
              word=u+v+w
              y=play(frame,undo(word))
              r=rank(bytes(y[i] for i in sites),colors)
              found[r]=min(found.get(r,99),len(word));tuples+=1
    expected={r:n for r,n in prices.items() if n<=4}
    assert found==expected
    assert Counter(prices.values())==Counter({int(k):v for k,v in
        meta['minimum_triple_price_histogram'].items()})
    out=dict(shallow_tuples=tuples,shallow_distinct=len(found),
        shallow_by_price=dict(sorted(Counter(found.values()).items())),
        frozen_uncompressed_sha256=sha256(raw).hexdigest(),
        result='Independent literal enumeration agrees through price four.')
    (ROOT/'results/global-checker-short-triple-palette-audit.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
