"""Find costed 10/10 complementary B-block entries in Pi's held-out source slice.

The inputs are read only. Each token is a solved-frame scramble; two charged
moves and paired physical transports produce a candidate entry. The first
256 tokens were used by Pi and are excluded here.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from time import monotonic
import json
import struct

from global_checker_guard_slice_seeds import ROOT, transform
from global_checker_interleaved_fiber import inv, mul
from global_checker_route import B, End
from global_checker_unseamed_three_run import act
from family_wave_dual import check
from model import frames, group_actions, identity, moves, play, solved, step, undo

SOURCE = Path('data/pi/audit-reverse-anchor')
OFFSET, LIMIT = 256, 65536


def main():
    start = monotonic()
    pair = json.loads((SOURCE/'repeated-edge.json').read_text())['pair']
    report = json.loads((ROOT/'results/global-checker-mixed-offsets.json').read_text())
    r, = [r for r in report['reports'] if (r['left'],r['right'])==(10,10)]
    bad = {play(identity,[int(c,16) for c in row['scramble']]) for row in r['offsets']}
    assert len(bad)==145 and sum(p[24:36]==identity[24:36] for p in bad)==1
    b = End(B)
    cinv = [inv(p) for p in b.core]
    corner_index = {p[:24]:i for i,p in enumerate(b.core)}
    visible = {act(solved[:24],p[:24]):i for i,p in enumerate(b.core)}
    assert len(visible)==len(corner_index)==11520
    group = group_actions()
    ep = [[p[i]-24 for i in range(24,36)] for p,_ in group]
    ec = [c for _,c in group]

    @lru_cache(None)
    def align(edge,want):
        for k,(p,c) in enumerate(group):
            if tuple(c[24+edge[ep[k][i]]]-24 for i in range(12))==want:
                return k
        raise AssertionError('no paired edge alignment')

    @lru_cache(None)
    def rename(k):
        p,c = group[k]
        pi = inv(p)
        return [moves.index(step(pi,step(m,p))) for m in moves]

    edge = lambda x: tuple(v-24 for v in x[24:36])
    canonical = tuple(pair['canonical_edge'])
    buckets = defaultdict(list)
    counts = Counter()
    files = []
    for a in pair['arrivals']:
        source = a['source']
        with (SOURCE/f'g{source}.right').open('rb') as f:
            f.seek(8*OFFSET)
            raw = f.read(8*LIMIT)
        assert len(raw)==8*LIMIT
        files.append(dict(source=source,offset=OFFSET,count=LIMIT,sha256=sha256(raw).hexdigest()))
        final = align(tuple(a['raw_edge']),canonical)
        fp,fc = group[final]
        for n,(token,) in enumerate(struct.iter_unpack('<Q',raw),OFFSET):
            length = token>>60
            counts['tokens'] += 1
            if length>11: continue
            counts['eligible'] += 1
            word = token&((1<<60)-1)
            frame = word>>(4*length)
            assert frame<12
            w = [(word>>(4*i))&15 for i in reversed(range(length))]
            x = play(frames[frame],w)
            initial = align(edge(x),tuple(a['source_edge']))
            ip,ic = group[initial]
            x = transform(x,ip,ic)
            z = transform(play(x,a['moves']),fp,fc)
            assert edge(z)==canonical
            ci = visible[z[:24]]
            key = step(z,cinv[ci])
            assert key[:24]==solved[:24]
            row = (length+len(a['moves']),source,n,frame,tuple(w),initial,final,ci,z)
            if any(old[-1]==z for old in buckets[key]):
                counts['duplicate_states'] += 1
            else:
                buckets[key].append(row)
                counts['distinct_entries'] += 1
    best = None
    valid_pairs = 0
    for rows in buckets.values():
        for i,x in enumerate(rows):
            for y in rows[i+1:]:
                # z_x * core_x^-1 = z_y * core_y^-1.
                h = mul(cinv[x[7]],b.core[y[7]])
                assert step(x[-1],h)==y[-1] and h[24:36]==identity[24:36]
                if h in bad: continue
                assert h!=identity
                valid_pairs += 1
                rank = (max(x[0],y[0]),x[0]+y[0],x[1:3],y[1:3])
                if best is None or rank<best[0]: best=(rank,x,y,h)
    def witness(row):
        cost,source,n,frame,w,initial,final,_,z = row
        arrival, = [a for a in pair['arrivals'] if a['source']==source]
        sol0 = [rename(initial)[m] for m in undo(w)]
        sol = [rename(final)[m] for m in undo(arrival['moves'])+sol0]
        assert len(sol)==cost
        check(z,sol,13)
        return sol
    result = dict(inputs=files,counts=dict(counts),valid_pairs=valid_pairs,
                  seconds_before_certificate=round(monotonic()-start,3))
    if best is None:
        return dict(**result,complete_blocks=0,
                    scope='No complementary full-state pair in the fixed held-out token window.')
    _,x,y,h = best
    sx,sy = witness(x),witness(y)
    # The 32 distance-11 actions are the complete complement of the 10-ball.
    misses = [play(identity,[int(c,16) for c in w]) for w in r['miss_scrambles']]
    hi = inv(h)
    edge_index = {p[24:36]:i for i,p in enumerate(b.trit)}
    core_index = {p[:24]:i for i,p in enumerate(b.core)}
    alt = []
    for u in misses:
        v = mul(hi,u)
        c,t = core_index[v[:24]],edge_index[v[24:36]]
        assert mul(b.core[c],b.trit[t])==v
        d = b.depth[81*c+t]
        assert d<=10
        target = step(x[-1],u)
        sol = undo(b.path(81*c+t))+sy
        assert len(sol)<=23
        check(target,sol,23)
        alt.append(len(sol))
    # A small direct-tail control complements the exhaustive missing-ball check.
    for c in range(32):
        u = b.core[c]
        if b.depth[81*c]>10: continue
        check(step(x[-1],u),undo(b.path(81*c))+sx,23)
    def row(r,sol):
        return dict(source=r[1],token_index=r[2],frame=r[3],word=list(r[4]),
                    initial_transport=r[5],final_transport=r[6],
                    state=r[-1].hex(),cost=len(sol),solution=''.join(format(m,'x') for m in sol))
    return dict(**result,complete_blocks=1,block_states=933120,holes=0,
        entries=[row(x,sx),row(y,sy)],relative_action=h.hex(),
        miss_replays=len(misses),direct_sample_replays=32,alternate_cost_range=[min(alt),max(alt)],
        seconds=round(monotonic()-start,3),
        scope='One full B-orbit block certified at <=23 by two <=13 entries and '
              'the 10/10 offset criterion. No global novelty or multi-block claim.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
