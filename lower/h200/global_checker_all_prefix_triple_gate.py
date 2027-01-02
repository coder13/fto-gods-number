"""Bounded full-state gate for one turn before a unit three-run segment."""
from collections import Counter,defaultdict
from itertools import product
from time import perf_counter
from hashlib import sha256
import gzip
import json
from global_checker_short_triple_inventory import inputs,A,B,S,ROOT
from global_checker_route import End
from model import moves,play,step,identity

def main():
    start=perf_counter()
    frame,entrances,sources=inputs()
    end=End(B)
    wanted=bytes(frame[i] for i in S[0])
    triples={}
    for side in (0,1):
        boards=(A,B)
        turns=[tuple(m for f in boards[b] for m in (f,f+8))
               for b in (side,1-side,side)]
        for w in product(*turns):
            p=play(identity,w)
            if p not in triples or w<triples[p]: triples[p]=w
    # Enumerate the candidate entries, keeping the cheapest actual word.
    entries={}
    passes=0
    for i,(source,head) in enumerate(zip(sources,entrances)):
        for m in range(16):
            x=step(source,moves[m])
            for p,w in triples.items():
                if bytes(x[p[j]] for j in S[0])!=wanted: continue
                passes+=1
                y=step(x,p)
                cost=5+len(head)+1+len(w)
                rec=(cost,i,(m,)+w)
                if y not in entries or rec<entries[y]: entries[y]=rec
    # A B action factors into commuting corner and trit actions. Index the
    # corner transporter for each baseline source, then check all other sites.
    corners=defaultdict(list)
    for i,s in enumerate(sources):
        for c,p in enumerate(end.core):
            corners[bytes(s[j] for j in p[:24])].append((i,c))
    assert all(len({bytes(s[j] for j in p[:24]) for p in end.core})==11520
               for s in sources)
    unmatched=[]
    dominated=[]
    orbit_only=[]
    receipts=[]
    for y,(cost,i,w) in entries.items():
        assert play(sources[i],w)==y
        best=None
        for b,c in corners.get(y[:24],()):
            z=step(sources[b],end.core[c])
            for t,p in enumerate(end.trit):
                if step(z,p)!=y: continue
                d=5+len(entrances[b])+end.depth[81*c+t]
                if best is None or d<best[0]: best=(d,b,81*c+t)
        if best is None:
            unmatched.append((y,(cost,i,w)))
        else:
            d,b,j=best
            bridge=end.path(j)
            assert play(sources[b],bridge)==y
            if d<=cost:
                receipts.append((y,i,w,cost,b,bridge,d))
            (dominated if d<=cost else orbit_only).append((y,(cost,i,w),best))
    def word(w): return ''.join(format(m,'x') for m in w) or '-'
    # Each row contains an exact full state and two charged ways to reach it.
    raw=''.join(f'{y.hex()}\t{i}\t{word(w)}\t{cost}\t{b}\t{word(bridge)}\t{d}\n'
                for y,i,w,cost,b,bridge,d in sorted(receipts)).encode()
    (ROOT/'results/global-checker-all-prefix-triple-bridges.tsv.gz').write_bytes(
        gzip.compress(raw,mtime=0))
    out=dict(source_count=len(sources),prefix_turns=16,
        literal_triples_per_prefix=1024,distinct_triple_actions=len(triples),
        selected_projection_passes=passes,distinct_entries=len(entries),
        price_dominated_entries=len(dominated),
        baseline_orbit_but_potential_price_improvement=len(orbit_only),
        outside_baseline_orbits=len(unmatched),
        bridge_receipts=len(receipts),bridge_sha256=sha256(raw).hexdigest(),
        baseline_distinct=15*933120,
        union_distinct_at_21_23=15*933120 if not unmatched and not orbit_only else None,
        remaining_at_21_23=1019744590233600000-15*933120
            if not unmatched and not orbit_only else None,
        baseline_bridge_margin_histogram=dict(sorted(Counter(rec[1][0]-rec[2][0]
            for rec in dominated).items())),
        outside_examples=[dict(source=r[1],word=''.join(format(m,'x') for m in r[2]),
            cost=r[0],state=y.hex()) for y,r in unmatched[:16]],
        potential_price_examples=[dict(cost=r[0],baseline_price=b[0],
            source=r[1],word=''.join(format(m,'x') for m in r[2]))
            for _,r,b in orbit_only[:16]],
        seconds=round(perf_counter()-start,3),
        scope='Fixed decoded slice 12, 15 pinned sources, one arbitrary turn, '
              'three unit-cost ABA/BAB runs, then B suffix. A dominated entry '
              'has a replayed baseline B bridge at no greater charged cost. '
              'Unmatched or more expensive bridges need further union accounting.')
    (ROOT/'results/global-checker-all-prefix-triple-gate.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
