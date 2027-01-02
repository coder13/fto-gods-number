"""Bounded variable-trit extension of the disjoint two-core sheet pilot.

Existing zero-trit sheets are retained. Extra sheets use prefixes <=2 and
trits induced by the two signs of one face on each side. Cross-trit
intersections are decided on full states, without expanding core pairs.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_disjoint_sheets import classes,prefixes
from global_checker_five_run_join import Transport,action
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul,proj
from global_checker_route import A,B,End
from extend23 import check
from model import solved,step,play,undo,moves

@dataclass
class Sheet:
    x:bytes
    w:tuple
    i:int
    j:int
    ra:int
    rb:int
    ta:bytes
    tb:bytes
    p:bytes
    q:bytes

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ends=(a,b)
    sidehist={(s,i):Counter(e.depth[81*c+i] for c in range(11520))
              for s,e in enumerate(ends) for i in range(81)}
    ts=[Transport(e,S[s]) for s,e in enumerate(ends)]
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    li={p:i for i,p in enumerate(lc)};ri={p:i for i,p in enumerate(rc)}
    assert set(li)==set(ri) and len(li)==11520
    cls,invs=classes(lc,[moves[m][:24] for m in a.moves[::2]])
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    enc=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    lt=[proj(p,S[1]) for p in a.trit]
    rt=[proj(p,S[0]) for p in b.trit]
    # A signed face move induces one of these trit permutations.
    def choices(end):
        support=set(range(24,36))|{36+3*f+k for f in (A if end is a else B) for k in range(3)}
        face=(A if end is a else B)[0]
        out=[0]
        for m in (face,face+8):
            p=bytes(moves[m][h] if h in support else h for h in range(60))
            out.append(end.trit.index(p))
        return out
    ais,bjs=choices(a),choices(b)
    setup=monotonic()-start
    groups=defaultdict(list);accepted=[];reject=Counter()
    def make(x,w,i,j):
        ra,ta=ts[0].which[enc(x,0)]
        xb=step(x,a.trit[i])
        rb,tb=ts[1].which[enc(xb,1)]
        if len(ts[0].stab[ra])!=1 or len(ts[1].stab[rb])!=1:return None
        p=mul(corner[x[:24]],invs[lc[ts[0].index[ta]]])
        q=invs[rc[ts[1].index[tb]]]
        edge=step(xb,b.trit[j])[24:36]
        return (edge,rb),Sheet(x,w,i,j,ra,rb,ta,tb,p,q)
    def insert(x,w,i,j,base=False):
        made=make(x,w,i,j)
        if made is None:reject['nonfree']+=1;return
        key,sh=made
        for old in groups[key]:
            if old.j==j:
                if old.ra!=sh.ra:continue
                u=mul(invs[old.p],sh.p)
                v=mul(old.q,invs[sh.q])
                if cls[u]!=cls[v]:continue
                reject['unpriced_conjugate']+=1
                return
            # Equal L orbit: for any new right core d, the unique old
            # right core is D*d, D=old.tb^-1*new.tb. Its corner action
            # is RC(D)*RC(d), so cancel RC(d) from the corner equation.
            rel=mul(inv(old.tb),sh.tb)
            di=ts[1].index[rel]
            xo=mul(old.p,lc[ts[0].index[old.ta]])
            xn=mul(sh.p,lc[ts[0].index[sh.ta]])
            fac=mul(inv(xo),xn)
            back=inv(rc[di])
            oldpal=enc(old.x,0)
            newpal=enc(sh.x,0)
            found=False
            for cn,cp in enumerate(lc):
                co=li[mul(mul(fac,cp),back)]
                yo=action(action(oldpal,ts[0].core[co]),rt[old.j])
                yn=action(action(newpal,ts[0].core[cn]),rt[j])
                if yo!=yn:continue
                if reject['cross_trit_exact']<8:
                    do=di
                    wo=list(old.w)+a.path(81*co+old.i)+b.path(81*do+old.j)
                    wn=list(w)+a.path(81*cn+i)+b.path(j)
                    # Use full labelled action rather than a corner check.
                    assert play(solved,wo)==play(solved,wn)
                found=True
                break
            if found:
                reject['cross_trit_exact']+=1
                return
        groups[key].append(sh);accepted.append(sh)
    raw=gzip.open(ROOT/'results/global-checker-disjoint-sheets.tsv.gz','rb').read()
    assert sha256(raw).hexdigest()==json.loads((ROOT/'results/global-checker-disjoint-sheets.json').read_text())['ledger_sha256']
    for line in raw.decode().splitlines():
        hx,ww=line.split('\t')
        insert(bytes.fromhex(hx),tuple(int(c,16) for c in ww),0,0,True)
    assert len(accepted)==913
    baseline=len(accepted)
    inv0=prefixes(2)
    for x,w in inv0:
        for i in ais:
          for j in bjs:
            if i or j:insert(x,w,i,j)
    select_seconds=monotonic()-start-setup
    hist={}
    for i in ais:
      for j in bjs:
        h=Counter()
        ha=Counter(a.depth[81*c+i] for c in range(11520))
        hb=Counter(b.depth[81*d+j] for d in range(11520))
        for u,n in ha.items():
          for v,m in hb.items():h[u+v]+=n*m
        hist[i,j]=h
    def count(rows,budget):
        return sum(n for sh in rows for d,n in hist[sh.i,sh.j].items()
                   if len(sh.w)+d<=budget)
    totals={str(k):count(accepted,k) for k in (21,23)}
    basecounts={str(k):count(accepted[:baseline],k) for k in (21,23)}
    checked=0
    for sh in accepted[baseline::max(1,(len(accepted)-baseline)//48)]:
        for c,d in ((0,0),(37,91),(137,211)):
            word=list(sh.w)+a.path(81*c+sh.i)+b.path(81*d+sh.j)
            if len(word)>23:continue
            x=play(solved,word)
            check(x,undo(word),23)
            checked+=1
    # Count each named one-side slice separately. A free palette determines
    # exactly one core, leaving the other core free. Slices may overlap.
    plan=json.loads((ROOT/'results/global-checker-guard-selected-slices.json').read_text())
    slices=[]
    for row in plan['rows']:
      side=row['side']
      for orbit in row['color_orbits']:
        pal=bytes(colors[side].index(v) for v in bytes.fromhex(orbit['representative']))
        counts={str(k):0 for k in (21,23)}
        for sh in accepted:
            if side==0:
                oid,t=ts[0].which[action(pal,inv(rt[sh.j]))]
                if oid!=sh.ra:continue
                c=ts[0].index[mul(inv(sh.ta),t)]
                fixed=a.depth[81*c+sh.i]
                opp=sidehist[1,sh.j]
            else:
                oid,t=ts[1].which[pal]
                if oid!=sh.rb:continue
                d=ts[1].index[mul(inv(sh.tb),t)]
                fixed=b.depth[81*d+sh.j]
                opp=sidehist[0,sh.i]
            for budget in (21,23):
                counts[str(budget)]+=sum(n for cost,n in opp.items() if cost+fixed+len(sh.w)<=budget)
        slices.append(dict(side=side,representative=orbit['representative'],counts=counts))
    raw=''.join(f'{sh.x.hex()}\t'+''.join(format(m,'x') for m in sh.w)+f'\t{sh.i}\t{sh.j}\n' for sh in accepted).encode()
    (ROOT/'results/global-checker-exact-sheets.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(prefix_depth=2,trits=[ais,bjs],baseline_sheets=baseline,
        accepted=len(accepted),extra_sheets=len(accepted)-baseline,rejected=reject,
        counts=totals,baseline_counts=basecounts,
        marginal={k:totals[k]-basecounts[k] for k in totals},
        named_slices=slices,dual_samples=checked,ledger_sha256=sha256(raw).hexdigest(),
        setup_seconds=round(setup,3),selection_seconds=round(select_seconds,3),
        total_seconds=round(monotonic()-start,3),
        scope='Exact unpriced-intersection disjoint fixed-frame sheets; fixed named-side slice counts are separate and may overlap. No historical novelty claim.')

if __name__=='__main__':print(json.dumps(main(),indent=2))
