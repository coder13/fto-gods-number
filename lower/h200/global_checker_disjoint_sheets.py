"""Disjoint costed two-core sheets with a conjugacy overlap test.

A bounded prefix is expanded once. Each retained prefix represents all
suffixes C_A(c) C_B(d), priced as two subgroup actions with trit zero.
This is a conservative packing, not the union of all such routes.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
from hashlib import sha256
from time import monotonic
import gzip,json
from global_checker_five_run_join import Transport
from global_checker_guard_slice_seeds import ROOT,S
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import A,B,End
from extend23 import check
from model import identity,moves,solved,step,play,undo

def classes(group,gens):
    group=set(group)
    invs={p:inv(p) for p in group}
    assert all(g in group for g in gens)
    ids={}
    for p in sorted(group):
        if p in ids:continue
        ix=len(ids)
        ids[p]=ix
        todo=[p]
        for q in todo:
            for g in gens:
                r=mul(mul(invs[g],q),g)
                assert r in group
                if r not in ids:ids[r]=ix;todo.append(r)
                else:assert ids[r]==ix
    assert len(ids)==len(group)
    return ids,invs

def prefixes(depth):
    seen={solved:()}
    layer=[solved]
    for _ in range(depth):
        nxt=[]
        for x in layer:
            w=seen[x]
            for m,p in enumerate(moves):
                y=step(x,p)
                if y not in seen:
                    seen[y]=w+(m,);nxt.append(y)
        layer=nxt
    return sorted(seen.items(),key=lambda item:(len(item[1]),item[0]))

@dataclass
class Sheet:
    state:bytes
    word:tuple
    a:int
    b:int
    p:bytes
    q:bytes

def main():
    start=monotonic()
    a,b=End(A),End(B)
    ts=[Transport(end,S[s]) for s,end in enumerate((a,b))]
    lc=[p[:24] for p in a.core];rc=[p[:24] for p in b.core]
    assert set(lc)==set(rc) and len(set(lc))==11520
    lrank={p:i for i,p in enumerate(lc)}
    rrank={p:i for i,p in enumerate(rc)}
    corner={step(solved,p)[:24]:p[:24] for p in a.core}
    gens=[moves[m][:24] for m in a.moves[::2]]
    cls,invs=classes(lc,gens)
    colors=[sorted({solved[h] for h in sites}) for sites in S]
    encode=lambda x,s:bytes(colors[s].index(x[h]) for h in S[s])
    setup=monotonic()-start
    inventory=prefixes(3)
    groups=defaultdict(list)
    rejected=Counter()
    controls=0
    accepted=[]
    for x,word in inventory:
        ra,ta=ts[0].which[encode(x,0)]
        rb,tb=ts[1].which[encode(x,1)]
        if len(ts[0].stab[ra])!=1 or len(ts[1].stab[rb])!=1:
            rejected['nonfree']+=1;continue
        ai=ts[0].index[ta];bi=ts[1].index[tb]
        xcorner=corner[x[:24]]
        p=mul(xcorner,invs[lc[ai]])
        q=invs[rc[bi]]
        key=(x[24:36],ra,rb)
        candidate=Sheet(x,word,ai,bi,p,q)
        collision=None
        for old in groups[key]:
            # Intersection of unpriced full sheets iff these are conjugate.
            u=mul(invs[old.p],p)
            v=mul(old.q,invs[q])
            if cls[u]==cls[v]:
                collision=old
                # Check a bounded number of algebraic intersections on
                # literal full states. Pricing is deliberately ignored.
                if controls<8:
                    z=next(z for z in lc if mul(mul(invs[z],u),z)==v)
                    def state_at(sh):
                        c=lrank[mul(invs[lc[sh.a]],z)]
                        d=rrank[invs[rc[sh.b]]]
                        return play(sh.state,a.path(81*c)+b.path(81*d))
                    assert state_at(old)==state_at(candidate)
                    controls+=1
                break
        if collision is not None:
            rejected['possible_unpriced_overlap']+=1;continue
        groups[key].append(candidate)
        accepted.append(candidate)
    scan=monotonic()-start-setup
    suffix=Counter()
    ha=Counter(a.depth[81*c] for c in range(11520))
    hb=Counter(b.depth[81*d] for d in range(11520))
    for da,na in ha.items():
      for db,nb in hb.items():suffix[da+db]+=na*nb
    counts={}
    for budget in (21,23):
        counts[budget]=sum(sum(n for d,n in suffix.items() if d+len(sh.word)<=budget)
                           for sh in accepted)
    # Independent literal samples, including nontrivial core choices.
    checked=0
    for sh in accepted[::max(1,len(accepted)//64)]:
        for c,d in ((0,0),(37,91),(137,211)):
            wa,wb=a.path(81*c),b.path(81*d)
            word=list(sh.word)+wa+wb
            if len(word)>23:continue
            x=play(solved,word)
            check(x,undo(word),23)
            checked+=1
    # The sorted prefix list plus the deterministic selection rule is the
    # certificate; store it so membership can be independently reconstructed.
    raw=''.join(f'{sh.state.hex()}\t'+''.join(format(m,'x') for m in sh.word)
                +'\n' for sh in accepted).encode()
    (ROOT/'results/global-checker-disjoint-sheets.tsv.gz').write_bytes(gzip.compress(raw,mtime=0))
    return dict(prefix_depth=3,prefix_states=len(inventory),accepted=len(accepted),
        buckets=len(groups),rejected=rejected,conjugacy_controls=controls,
        suffix_price_histogram=dict(sorted(suffix.items())),
        certified_distinct=counts,dual_samples=checked,
        prefix_depth_histogram=dict(sorted(Counter(len(sh.word) for sh in accepted).items())),
        ledger_sha256=sha256(raw).hexdigest(),setup_seconds=round(setup,3),
        selection_seconds=round(scan,3),total_seconds=round(monotonic()-start,3),
        scope='Disjoint fixed-frame sheets with A-core then B-core, both trits '
              'zero and prefixes of at most three moves. Counts include only '
              'the chosen sheets, with all suffix costs charged. No global novelty.')
if __name__=='__main__':print(json.dumps(main(),indent=2))
