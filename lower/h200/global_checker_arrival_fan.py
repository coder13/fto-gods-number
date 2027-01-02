"""Check disjointness of translated checkerboard slices by edge orbits."""
from collections import Counter
from itertools import product
from global_checker_batch_generate import entry, AF, BF
from model import frames, play, rotations, step, identity, moves
from pathlib import Path

def audit():
    paths = Path(__file__).parent/'results/family-wave/mixed-aligned/receipts.tsv.paths'
    routes = {'6367b6bf','436f6367'}
    roots = []
    for line in paths.read_text().splitlines():
        t,v,u,w,h = line.split()
        if h not in routes:
            continue
        f,x = entry(t,v)
        g,y = entry(u,w)
        root = play(frames[f],x)
        assert len(x)==len(y)==13 and play(root,map(lambda a:int(a,16),h))==play(frames[g],y)
        roots.append(root)
    assert len(roots)==2
    trits = [play(identity,[f+8*(d-1) for f,d in zip(BF,ds) if d])
             for ds in product(range(3), repeat=4)]
    assert len({p[24:36] for p in trits})==81
    tails = [identity]+[moves[f+s] for f in AF for s in (0,8)]
    counts=Counter()
    for root,t,m in product(roots,trits,tails):
        y=step(step(root,t),m)
        orbit={step(y,r)[24:36] for r in rotations}
        assert len(orbit)==12
        counts[min(orbit)]+=1
    print("Edge orbit multiplicities",sorted(Counter(counts.values()).items()))
    print("Rotation classes at least",len(counts)*11520,"at most",sum(counts.values())*11520)

if __name__=='__main__':
    audit()


def pack(core, trits, balls, relative, coordinate):
    """Keep one source edge and tail per final fixed-frame edge."""
    from global_checker_multi_arrival_masks import FULL, translate
    from operator import itemgetter
    from collections import defaultdict
    from functools import lru_cache
    paths = Path(__file__).parent/'results/family-wave/mixed-aligned/receipts.tsv.paths'
    visible = {step(frames[0], p)[:24]:p for p in core}
    assert len(visible)==11520
    getters = [itemgetter(*p[24:36]) for p in trits]
    tails = [itemgetter(*(i-24 for i in moves[f+s][24:36])) for f in AF for s in (0,8)]
    @lru_cache(None)
    def misses(route):
        c,t = coordinate(play(identity,tuple(int(m,16) for m in route)))
        rows = balls[9]
        lost = [0]*81
        for j,m in enumerate(rows):
            if m == FULL: continue
            bits = FULL ^ (m | translate(rows[relative(c,j)],t))
            while bits:
                bit = bits & -bits
                lost[bit.bit_length()-1] += 1
                bits ^= bit
        return lost
    groups = defaultdict(set)
    holes = Counter()
    by_pattern = defaultdict(Counter)
    from global_checker_route import B_SITES
    raw_label = [itemgetter(*(p[i] for i in B_SITES)) for p in trits]
    for line in paths.read_text().splitlines():
        t,v,u,w,h=line.split()
        f,x=entry(t,v)
        g,y=entry(u,w)
        state=play(frames[f],x)
        assert len(x)==len(y)==13 and play(state,[int(m,16) for m in h])==play(frames[g],y)
        key,i=min((get(state),i) for i,get in enumerate(getters))
        corner=visible[state[:24]]
        normalized=step(step(state,trits[i]), bytes(corner.index(j) for j in identity))
        assert normalized[:24]==frames[0][:24] and tuple(normalized[24:36])==key
        if normalized[36:] in groups[key]: continue
        groups[key].add(normalized[36:])
        for j,n in enumerate(misses(h)):
            if n:
                e=getters[j](state)
                holes[e] += n
                by_pattern[e][raw_label[j](state)] += n
    from global_checker_route import B_SITES
    assert all(all(p[i]==i for i in B_SITES) for p in core)
    endings=[identity]+[moves[f+s] for f in AF for s in (0,8)]
    assert all({p[i] for i in B_SITES}==set(B_SITES) for p in endings+trits)
    base={}
    origins={}
    for key,rows in groups.items():
        for idx,p in enumerate(trits):
            e=tuple(key[j-24] for j in p[24:36])
            assert e not in base
            base[e]=len(rows)*11520
            origins[e]=(key,idx)
    # Identity tail gets priority since its budget allows the complete block.
    selected=base.copy()
    for e,n in base.items():
        weight=n-holes[e]
        for tail in tails:
            dest=tail(e)
            if dest not in base and weight>selected.get(dest,0):
                selected[dest]=weight
    # For contested destinations only, compare the B palette of every
    # source family. This palette is constant across all 11,520 core actions.
    # Recover predecessors by inverting the final turn, avoiding a fan index.
    back=[itemgetter(*(i-24 for i in moves[(f+s)^8][24:36])) for f in AF for s in (0,8)]
    @lru_cache(None)
    def palette_map(idx,j):
        return itemgetter(*(trits[idx][endings[j][i]]-36 for i in B_SITES))
    def palette(e,j):
        key,idx=origins[e]
        return set(map(palette_map(idx,j),groups[key]))
    def weights(e,j):
        key,idx=origins[e]
        mass=Counter(map(palette_map(idx,j),groups[key]))
        result={k:11520*v for k,v in mass.items()}
        if j and e in by_pattern:
            perm=itemgetter(*(B_SITES.index(endings[j][i]) for i in B_SITES))
            for label,loss in by_pattern[e].items():
                result[perm(label)]-=loss
            assert min(result.values())>=0 and sum(result.values())==base[e]-holes[e]
        return result
    refined=extra=contested=retained=0
    for dest in selected:
        offers=[]
        for j,rev in enumerate(back,1):
            e=rev(dest)
            if e in base:
                offers.append((base[e]-holes[e],e,j))
        if len(offers)+(dest in base)<2: continue
        contested+=1
        offers.sort(reverse=True)
        # Lock original slices, then take the strongest new offer per
        # unoccupied palette. No competing slices are added together.
        locked=palette(dest,0) if dest in base else set()
        best={}
        for _,e,j in offers:
            for label,value in weights(e,j).items():
                if label not in locked and value>best.get(label,0):
                    best[label]=value
        gain=sum(best.values())+base.get(dest,0)-selected[dest]
        assert gain>=0
        refined+=gain
        if dest in base:
            used=palette(dest,0)
        else:
            value,e,j=offers.pop(0)
            assert value==selected[dest]
            used=palette(e,j)
        for value,e,j in offers:
            labels=palette(e,j)
            if used.isdisjoint(labels):
                extra+=value
                retained+=1
                used.update(labels)
    assert refined>=extra
    print("Per-pattern gain",refined,"selected union",sum(selected.values())+refined)
    print("Contested edges",contested,"extra offers",retained,"extra states",extra,
          "palette-disjoint union",sum(selected.values())+extra)
    print("Fixed-frame blocks",sum(map(len,groups.values())), "base",sum(base.values()),
          "edge-disjoint addition",sum(selected.values())-sum(base.values()),
          "selected union",sum(selected.values()), "all offers",9*sum(base.values())-8*sum(holes.values()))
