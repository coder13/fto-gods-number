"""Partition the named family census by the minimum setup needed for free edges."""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from body_census import fixed_centres
from global_checker_cells import ROOT, TOTAL
from global_checker_limits import (A, B, BITS, FIRST, CENTRES, EDGES, G, Router, edge,
                                   generated, image, inverse, times)
from model import group_actions, moves, parity, require, rotations, solved


def labels(x,y):
    # Label a slot by its row and the row its column misses.
    missing = [next(b for b in y if not set(a)&set(b)) for a in x]
    return {(i,j):next(iter(set(a)&set(b))) for i,a in enumerate(x)
            for j,b in enumerate(missing) if i!=j}


def lift(p,q,home):
    slots = labels(p,q)
    for h in [(0,1,2,3),(1,0,2,3)]:
        e = bytearray(12)
        for (i,j),k in slots.items():
            e[k] = home[h[i],h[j]]
        if not parity(e):
            return bytes(e)
    raise ValueError('no even lift')


def exceptional(bad):
    # Use the sparse pair intersections. A first partition tied on B
    # and a second tied on A are necessary and sufficient.
    def packed(pool):
        return [(p,sum(1<<(12*i+j) for t in p for i,j in combinations(t,2))) for p in pool]
    a,b = map(packed,bad)
    return {(p,q) for p,i in b for q,j in a if not i&j}


def bucket(router,bad,p,q):
    x,y = [tuple(sorted(t)) for t in router.patterns]
    if p==y and q==x:
        return 'two_opposite'
    if p in bad[0] and q in bad[1]:
        return 'all_tied'
    return 'one_opposite'


def ledger(path):
    if path:
        rows = {bytes.fromhex(line.split()[0]) for line in path.read_text().splitlines()}
    else:
        from global_frontier_snapshot import batch_keys, expand, table
        rows = table(ROOT/'global-return-completed.tsv') | table(ROOT/'family-wave/seams-additional.txt')
        rows |= set.union(*expand({solved[24:]},5))
        rows |= batch_keys(ROOT/'family-wave/batch')
    snapshot = json.loads((ROOT/'global-frontier-snapshot.json').read_text())
    digest = sha256(''.join(x.hex()+'\n' for x in sorted(rows)).encode()).hexdigest()
    require(digest==snapshot['keys_sha256'] and len(rows)==snapshot['completed'],'family snapshot')
    return rows,snapshot


def setup_bank(router,pairs):
    # For each P,Q keep a bit per single move that opens AB or BA.
    exits = [{p:sum((image(p,inverse(m)) not in bad)<<i
                    for i,m in enumerate(router.shifts)) for p in bad} for bad in router.bad]
    hist = Counter(exits[1][p] | exits[0][q] for p,q in pairs)
    require(hist[0]==1,'two-turn pair')
    del hist[0]
    # All-order failure for one partition requires an opposite pair of
    # whole faces. A turn on any other axis breaks this condition.
    tied = set.intersection(*router.bad)
    for p in tied:
        for i,m in enumerate(router.shifts):
            face = tuple(j for j,x in enumerate(m) if x!=j)
            require((image(p,inverse(m)) in tied)==(face in p),'axis test')
    for p,q in pairs:
        if p in tied and q in tied:
            require(not set(p)&set(q) and
                    (exits[0][p]|exits[1][p]|exits[0][q]|exits[1][q])==65535,
                    'every move must escape')
    # Every successful bank has a successful superset. To rule out
    # size five or smaller it therefore suffices to test the five-sets.
    def good(choice):
        bits = sum(1<<i for i in choice)
        return all(bits & m for m in hist)
    require(not any(map(good,combinations(range(16),5))),'five suffice')
    choices = [t for t in combinations(range(16),6) if good(t)]
    require(len(choices)==64 and choices[0]==FIRST,'six-choice banks')
    return dict(first_bank=list(choices[0]),minimal_banks=len(choices),
                grid_pairs_by_number_of_single_moves={str(i):sum(n for m,n in hist.items()
                    if m.bit_count()==i) for i in sorted({m.bit_count() for m in hist})})


def census(keys=None):
    require(__debug__,'enable assertions for the body census')
    router = Router()
    home = labels(*router.patterns)
    bad = router.bad
    candidates = exceptional(bad)
    bank = setup_bank(router,candidates)
    require(len(candidates)*12==1459692,'exceptional grids')
    group = group_actions()
    actions = [(edge(p),edge(c)) for p,c in group]
    right = {inverse(p) for p,c in actions}
    require(len(right)==48 and len(set(actions))==576,'edge symmetries')
    # The twelve even lifts are equivalent under the pure edge
    # relabellings. Every one of the 48 site maps specifies the swap.
    grid_actions = set()
    for p,c in actions:
        cp = [image(t,inverse(c)) for t in router.patterns]
        base = [tuple(sorted(t)) for t in router.patterns]
        require(cp in [base,base[::-1]],'label action')
        grid_actions.add((inverse(p),cp!=base))
    require(len(grid_actions)==48,'orientation ambiguity')
    pure = [c for p,c in actions if p==bytes(range(12))]
    require(len(pure)==12 and all(not parity(c) for c in pure) and
            all(image(p,c)==tuple(sorted(p)) for c in pure for p in router.patterns),
            'pure labels')
    gens = [[edge(moves[f]) for f in fs] for fs in (A,B)]
    starts = [generated(t) for t in gens]
    ends = [set(generated(t+list(map(edge,rotations)))) for t in gens]
    def multiplicity(e,i,j):
        back = inverse(e)
        return sum(times(back,times(t,e)) in ends[j] for t in starts[i])
    @cache
    def fixed(i):
        return fixed_centres(*group[i])
    def pull(e):
        back = inverse(e)
        return tuple(image(t,back) for t in router.patterns)
    edges, families, orbits, orders = Counter(),Counter(),Counter(),Counter()
    test_routes = 0
    while candidates:
        p,q = next(iter(candidates))
        e = lift(p,q,home)
        require(pull(e)==(p,q),'wrong lift')
        kind = bucket(router,bad,p,q)
        images = {(image(q if s else p,r),image(p if s else q,r)) for r,s in grid_actions}
        require(images<=candidates and all(bucket(router,bad,*x)==kind for x in images),
                'exception type not invariant')
        candidates -= images
        fix = [i for i,(a,b) in enumerate(actions) if times(b,times(e,a))==e]
        require(len(fix)*len(images)*12==576,'edge orbit')
        num = sum(map(fixed,fix))
        require(num%len(fix)==0,'Burnside remainder')
        edges[kind] += 12*len(images)
        families[kind] += num//len(fix)
        orbits[kind] += 1
        orders[len(fix)] += 1
        require(multiplicity(e,0,1)>1 and multiplicity(e,1,0)>1,'initial ties')
        routes = router.setups(e)
        require(router.first(e) in routes,'fixed choices')
        require(len(routes[0][0])==(2 if kind=='two_opposite' else 1),'shortest setup')
        other = router.setups(e,BITS)
        require(router.first(e,all_orders=True) in other,'all choices')
        if kind=='all_tied':
            routes = other
            require(len({path for path,o in routes})==16 and len(routes[0][0])==1,'all orders')
        if kind=='two_opposite':
            require({times(edge(r),bytes.fromhex('05040706010003020b0a0908')) for r in rotations}
                    =={times(e,edge(r)) for r in rotations},'opposite edge class')
        # Check the chosen move(s) on the edge row using subgroup
        # membership in the original orientation.
        path,order = routes[0]
        for m in path:
            e = times(e,edge(moves[m]))
        start,end = divmod(BITS.index(order),2)
        require(multiplicity(e,start,end)==1,'setup replay')
        test_routes+=1
    require(edges['all_tied']==2304 and edges['two_opposite']==12,'exception counts')
    closed,snap = ledger(keys)
    done = Counter()
    for body in closed:
        p,q = pull(bytes(i-24 for i in body[:12]))
        kind = bucket(router,bad,p,q) if p in bad[1] and q in bad[0] else 'free'
        done[kind] += 1
    families['free'] = snap['total']-sum(families.values())
    edges['free'] = EDGES-sum(edges.values())
    orbits['free'] = 416888-sum(orbits.values())
    result = {}
    for kind in ('free','one_opposite','two_opposite','all_tied'):
        result[kind] = dict(oriented_edges=edges[kind],edge_orbits=orbits[kind],
                            positions=edges[kind]//12*CENTRES**2*G,
                            families=families[kind],completed=done[kind],
                            outstanding=families[kind]-done[kind])
    require(sum(r['positions'] for r in result.values())==TOTAL and
            sum(r['outstanding'] for r in result.values())==snap['remaining'],'ledger accounting')
    return dict(keys_sha256=snap['keys_sha256'],edge_setup_replays=test_routes,bank=bank,
                exceptional_edge_stabilizers={str(k):v for k,v in sorted(orders.items())},
                strata=result)


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keys',type=Path,help='optional existing snapshot with matching SHA256')
    print(json.dumps(census(parser.parse_args().keys),indent=2))
