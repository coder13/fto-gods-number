"""Project the fixed pack into the five control stripes under all paired transports."""
from projected_intersection import *
from model import frames
h=repo/'lower/h200'
from global_checker_guard_slice_seeds import S
g=packdata()
end=End(B)
cores={bytes(frame[t[i]] for i in other):i for i,t in enumerate(end.core)}
trits={bytes(frame[t[i]] for i in range(24,36)):i for i,t in enumerate(end.trit)}
assert len(cores)==11520 and len(trits)==81
gate=json.loads((h/'results/global-checker-stripe-residual-gate.json').read_text())
def project(v,p,c):return bytes(c[v[p[i]]] if v[p[i]]!=255 else 255 for i in range(60))
def dec(v):return project(v,inv(p),inv(c))
union={}
for r in gate['rows']:
    x=bytearray([255]*60)
    x[24:36]=bytes.fromhex(r['edge'])
    for j,v in zip(S[r['side']],bytes.fromhex(r['selected_palette'])):x[j]=v
    x=bytes(x)
    n=0;tested=0;hits={}
    for pp,cc in group_actions():
        got=project(x,pp,cc)
        fixed=bytes(got[j] for j in side)
        if fixed not in (z,bytes([255])*12):continue
        raw=dec(got)
        edge=bytes(frame.index(i,24,36) for i in raw[24:36])
        key=edge_key(edge,end.trit)
        if key not in g:continue
        n+=1
        # In this particular test no matching edge fixes the same side as the pack.
        assert 255 not in [raw[i] for i in other] and 255 in fixed
        for w in g[key].values():
            u=list(decode(w));needed=play(raw,undo(u));tested+=1
            t=trits[needed[24:36]]
            k=cores.get(bytes(needed[j] for j in other))
            if k is None:continue
            path=end.path(81*k+t)+u
            actual=sel(play(frame,path))
            original=project(actual,inv(pp),inv(cc))
            assert all(v==255 or original[i]==v for i,v in enumerate(x))
            native=rename(inv(pp),rename(p,undo(path)))
            check(original,native,21)
            if original not in hits or len(native)<len(hits[original]):hits[original]=native
    print(r['label'],'paired alignments',n,'tested',tested,'distinct hits',len(hits))
    for x,w in hits.items():
        if x not in union or len(w)<len(union[x]):union[x]=w
if union:
    (here/'projected-stripes.tsv').write_text(''.join(x.hex()+' '+''.join(format(i,'x') for i in w)+'\n' for x,w in sorted(union.items())))
from global_checker_stripe_price_masks import read_shells,minimum_price
from global_checker_route import A
shells=read_shells(h/'results/global-checker-stripe-price-shells.tsv.gz')
corner=End(A).visible
for x,w in sorted(union.items()):
    r,=[r for r in gate['rows'] if x[24:36].hex()==r['edge'] and bytes(x[i] for i in S[r['side']]).hex()==r['selected_palette']]
    cost=minimum_price(r['label'],x,r['side'],r['opposite_colors'],corner,shells)
    print(r['label'],'pack exhibited',len(w),'existing minimum',cost)
