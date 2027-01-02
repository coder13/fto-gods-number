"""Exact priced two-run completion of an arbitrary full-state head.

The edge mask filters trit pairs. One center side recovers the first
core, and the regular corner action recovers the second. Full replay
checks the other center side. This is a bounded control, not a slice solve.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import groupby
from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json

from global_checker_route import A, B, End
from global_checker_guard_slice_seeds import S
from model import identity, solved, moves, step, play, undo
from extend23 import check

ROOT = Path(__file__).resolve().parent
BOARDS = (A, B)
ZONES = (S[1], S[0])  # A then B

def inv(p):
    return bytes(p.index(i) for i in range(len(p)))

def mul(p,q):
    return bytes(p[i] for i in q)

def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask ^= bit

class Join:
    def __init__(self):
        self.ends = [End(A), End(B)]
        a,b = self.ends
        assert set(a.corner)==set(b.corner) and set(a.visible)==set(b.visible)
        from model import frames
        assert all(f[:24] in a.visible for f in frames)
        self.edge = [[bytes(i-24 for i in p[24:36]) for p in e.trit]
                     for e in self.ends]
        assert all(len(set(row))==81 for row in self.edge)
        self.minprice = [[min(e.depth[t::81][1:]) if t==0
                          else min(e.depth[t::81]) for t in range(81)]
                         for e in self.ends]
        # For t=0 omit only the identity full action.
        self.affordable = [[sum(1<<t for t,d in enumerate(ds) if d<=c)
                            for c in range(22)] for ds in self.minprice]
        self.pairs = []
        for s in (0,1):
            table = defaultdict(dict)
            for a,p in enumerate(self.edge[s]):
                for b,q in enumerate(self.edge[1-s]):
                    key = mul(p,q)
                    table[key][a] = table[key].get(a,0) | (1<<b)
            self.pairs.append(dict(table))
        self.center_inv = []
        for s,e in enumerate(self.ends):
            zone = ZONES[1-s]
            self.center_inv.append([inv(bytes(zone.index(p[i]) for i in zone))
                                    for p in e.core])

    @lru_cache(maxsize=16)
    def preimages(self, board, wanted):
        out = defaultdict(list)
        for c,p in enumerate(self.center_inv[board]):
            out[bytes(wanted[i] for i in p)].append(c)
        return out

    def complete(self, x, y, first, budget):
        """All nonidentity two-run action pairs taking x to y in budget."""
        assert 2 <= budget <= 21
        s, v = first, 1-first
        e, f = self.ends[s], self.ends[v]
        edge = bytes(x[24:36].index(z) for z in y[24:36])
        edge_pairs = self.pairs[s].get(edge,{})
        gx = f.core[f.visible[x[:24]]][:24]
        gy = f.core[f.visible[y[:24]]][:24]
        zone = ZONES[v]
        hits = set()
        counts = dict(edge_pairs=0, center_candidates=0, full_hits=0)
        for a, mask in edge_pairs.items():
            da = self.minprice[s][a]
            if da >= budget: continue
            mask &= self.affordable[v][budget-da]
            for b in members(mask):
                counts['edge_pairs'] += 1
                wanted = step(y,inv(f.trit[b]))
                src = bytes(x[i] for i in zone)
                dst = bytes(wanted[i] for i in zone)
                for c in self.preimages(s,dst).get(src,()):
                    counts['center_candidates'] += 1
                    p1 = e.core[c][:24]
                    need = mul(inv(mul(gx,p1)),gy)
                    d = f.corner.get(need)
                    if d is None: continue
                    r1, r2 = 81*c+a, 81*d+b
                    if e.depth[r1]+f.depth[r2] > budget: continue
                    if not e.depth[r1] or not f.depth[r2]: continue
                    z = step(step(step(step(x,e.core[c]),e.trit[a]),f.core[d]),f.trit[b])
                    if z == y: hits.add((r1,r2))
        counts['full_hits'] = len(hits)
        return hits, counts

    @lru_cache(maxsize=12)
    def brute_choices(self, s, budget):
        # Independent full permutations obtained by replaying shortest
        # subgroup words, without using the edge/center/corner join.
        e = self.ends[s]
        return [(r,d,play(identity,e.path(r)))
                for r,d in enumerate(e.depth) if 0<d<budget]

    def brute(self, x, y, first, budget):
        left = self.brute_choices(first,budget)
        right = self.brute_choices(1-first,budget)
        out = set()
        for r,d,p in left:
            z = step(x,p)
            for t,c,q in right:
                if d+c<=budget and step(z,q)==y: out.add((r,t))
        return out

def main():
    start = perf_counter()
    path = ROOT/'results/global-checker-two-run-tail-fixture.tsv'
    join = Join()
    setup = perf_counter()-start
    rows = []
    for line in path.read_text().splitlines():
        label,_,state,word = line.split()
        y = bytes.fromhex(state)
        solution = [int(c,16) for c in word]
        goal = check(y,solution,21)
        gen = undo(solution)
        runs = [list(g) for _,g in groupby(gen,key=lambda m:int(m%8 in B))]
        tail = runs[-2]+runs[-1]
        head = gen[:-len(tail)]
        cap = len(tail)
        assert 2<=cap<=5
        x = play(goal,head)
        first = int(tail[0]%8 in B)
        t = perf_counter()
        hits,counts = join.complete(x,y,first,cap)
        join_time = perf_counter()-t
        t = perf_counter()
        direct = join.brute(x,y,first,cap)
        brute_time = perf_counter()-t
        assert hits == direct and hits
        for r1,r2 in hits:
            path2 = head+join.ends[first].path(r1)+join.ends[1-first].path(r2)
            check(y,undo(path2),21)
        # A fixed target with nearby, usually unsuccessful heads exercises
        # the reusable mask and both orders. These are diagnostic queries.
        trials = []
        for xx in [x] + [step(x,moves[m]) for m in (0,3,5,7)]:
            for order in (0,1):
                t = perf_counter()
                hh,cc = join.complete(xx,y,order,cap)
                jt = perf_counter()-t
                t = perf_counter()
                bb = join.brute(xx,y,order,cap)
                bt = perf_counter()-t
                assert hh == bb
                trials.append(dict(order=order,**cc,join_seconds=jt,brute_seconds=bt))
        # Change a center color while preserving corners and edges.
        changed = bytearray(y)
        zone = ZONES[0]
        i = zone[0]
        j = next(j for j in zone if changed[j] != changed[i])
        changed[i],changed[j] = changed[j],changed[i]
        for order in (0,1):
            hh,_ = join.complete(x,bytes(changed),order,cap)
            assert hh == join.brute(x,bytes(changed),order,cap)
        rows.append(dict(label=label,head_turns=len(head),first_board=first,
                         tail_budget=cap,**counts,join_seconds=join_time,
                         brute_seconds=brute_time,diagnostic_trials=trials))
    # Synthetic controls cover both board orders and a changed target.
    for first in (0,1):
        x = play(solved,[0,3,6,5,4,7])
        e,f = join.ends[first],join.ends[1-first]
        r = next(r for r,d in enumerate(e.depth) if d==2)
        t = next(r for r,d in enumerate(f.depth) if d==3)
        y = play(x,e.path(r)+f.path(t))
        hits,_ = join.complete(x,y,first,5)
        assert (r,t) in hits and hits==join.brute(x,y,first,5)
    trials = [t for row in rows for t in row['diagnostic_trials']]
    out = dict(fixture_sha256=sha256(path.read_bytes()).hexdigest(),
               original_source_sha256='bd3076e6534f9a76703e8beb442b7b3a19e3dd831e4dd4e9557f8afb6e0f229c',
               edge_product_keys=[len(table) for table in join.pairs],
               center_mutation_controls=10, diagnostic_queries=len(trials),
               diagnostic_full_hits=sum(t['full_hits'] for t in trials),
               diagnostic_edge_pairs=sum(t['edge_pairs'] for t in trials),
               diagnostic_center_candidates=sum(t['center_candidates'] for t in trials),
               diagnostic_join_seconds=sum(t['join_seconds'] for t in trials),
               diagnostic_brute_seconds=sum(t['brute_seconds'] for t in trials),
               setup_seconds=setup,total_seconds=perf_counter()-start,
               rows=rows,synthetic_order_controls=2,
               scope='Exact two-run completion for five frozen long heads and '
                     'two planted controls. No full-slice scan or new coverage.')
    out['maximum_trit_pair_multiplicity'] = [
        max(sum(mask.bit_count() for mask in v.values()) for v in table.values())
        for table in join.pairs]
    (ROOT/'results/global-checker-two-run-tail.json').write_text(
        json.dumps(out,indent=2)+'\n')
    print('rows',[(r['label'],r['edge_pairs'],r['center_candidates'],r['full_hits'])
                  for r in rows])
    print('seconds',round(out['total_seconds'],3),'setup',round(setup,3))

if __name__ == '__main__': main()
