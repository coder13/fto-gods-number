"""Conditional global capacity bound for coverage via uniform whole center-pair fibers."""
from pathlib import Path
import json,sys
base=Path(__file__).resolve().parent
root=Path(sys.argv[1])
stats=json.loads((root/'center-word-cumulative-verified.json').read_text())
logs=[json.loads(r) for r in (root/'center-word-cumulative-run.log').read_text().splitlines() if r.startswith('{')]
cap,=[r for r in logs if r.get('stage')=='capacity']
end,=[r for r in logs if r.get('stage')=='complete']
n20=sum(cap['orbit_size_histogram'].values())
m20=sum(int(k)*v for k,v in cap['orbit_size_histogram'].items())
assert m20==stats['eligible_raw_pairs']==3024 and n20==stats['eligible_center_orbits']==10
N=stats['total_raw_center_pairs'];Q=stats['total_center_orbits'];F=stats['fiber_population']
assert (N,Q,F)==(369600**2,237227020,239500800*11520)
# Read independent spherical layer maxima to veto a uniformly solved <=19 source.
sph=[json.loads(l) for l in (root/'center-word-fiber-fast-run.log').read_text().splitlines() if l.startswith('{')]
mx={r['depth']:r['max_entry'] for r in sph if r['stage']=='layer'}
upper19=1+sum(mx[i] for i in range(1,20))
assert upper19==374906636186 and upper19<F
r=[1,16,208]
for i in range(3,21):r.append(12*(r[i-1]+r[i-2]))
assert int(end['weighted_cumulative_words'])==12*sum(r)
model=[bytes(map(int,l.split())) for l in (base.parent/'upper-here/model.txt').read_text().splitlines()]
moves=model[:16];id=bytes(range(60))
def act(x,p):return bytes(x[i] for i in p)
ball={id};sizes=[1]
for i in range(3):
    ball.update({act(p,m) for p in ball for m in moves})
    sizes.append(len({p[36:] for p in ball}))
assert sizes==[1,17,225,2913]
for row in model[31:607]:
    p=row[:60]
    assert {act(p,m) for m in moves}=={act(m,p) for m in moves}
    assert set(p[36:])==set(range(36,60))
# Grant every possible image of a price-20 source for free. For other target pairs
# any eligible source can supply at most 225 images in the remaining two turns.
def ceildiv(n,m):return (n+m-1)//m
def bound(named,orbits):
    raw=N-named
    q=Q-orbits
    return dict(targets_outside_price20=raw,orbit_targets_outside_price20=q,
                min_raw_source_pairs=ceildiv(raw,225),
                min_source_pair_orbits=ceildiv(q,225),
                min_full_state_orbits=ceildiv(ceildiv(raw,225)*F,576))
print('radii',sizes,'max uniform <=19',upper19,'word census through20',int(end['weighted_cumulative_words']))
print('grant all price20 images for free',m20*sizes[3],n20*sizes[3])
print(bound(m20*sizes[3],n20*sizes[3]))
# Independently enumerate the eligible target union with sticker pullbacks.
if (root/'center-word-capacity-routes-verified.json').exists():
    from collections import Counter
    from itertools import combinations
    routes=json.loads((root/'center-word-capacity-routes-verified.json').read_text())
    exact=routes['union']
    # Regenerate the balanced four-colour ranks without external binary tables.
    places = set(range(12))
    codes = []
    for a in combinations(range(12),3):
        rest = places.difference(a)
        for b in combinations(rest,3):
            rem = rest.difference(b)
            for c in combinations(rem,3):
                codes.append(sum(1 << (2*i) for i in b) + sum(2 << (2*i) for i in c)
                             + sum(3 << (2*i) for i in rem.difference(c)))
    codes.sort()
    assert len(set(codes)) == 369600
    actions=[(row[36:60],row[60:]+bytes(196)) for row in model[31:607]]
    def orbit(x):
        tab=bytes(36)+x+bytes(196)
        return {p.translate(tab).translate(c) for p,c in actions}
    targets=set()
    for entry in routes['eligible']:
        x=bytearray(id)
        for k,colors in zip('ab',[(39,40,42,43),(36,37,38,41)]):
            val=codes[entry[k]]
            for i in range(12):
                x[36+3*(colors[i//3]-36)+i%3]=colors[(val>>(2*i))&3]
        assert len(orbit(x[36:]))==entry['orbit_size'] and entry['words']>=F
        targets.update(t[36:].translate(bytes(x)+bytes(196)) for t in ball)
    dist=Counter()
    while targets:
        images=orbit(targets.pop())
        targets.difference_update(images)
        dist[str(576//len(images))]+=1
    total=sum(576//int(k)*v for k,v in dist.items())
    assert dist==exact['stabilizers'] and total==exact['raw_pairs'] and sum(dist.values())==exact['orbits']
    print('actual union for all eligible orbits',total,sum(dist.values()))
    print(bound(total,sum(dist.values())))
