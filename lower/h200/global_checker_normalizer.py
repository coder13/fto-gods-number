"""Costed left-normalizer transfer of a fixed-edge atlas.

A word a permuting the solved centre colour blocks defines a well-defined
left action on visible states. The short-word MITM is exhaustive through 6
for this normalizer predicate. The selected union retains one image per
literal named-slice/edge bucket; it makes no unrestricted completeness claim.
Run after global_checker_normalizer_source.py --execute.
"""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
from time import monotonic

from extend23 import check, rename
from global_checker_guard_slice_seeds import S, inv, transform
from global_checker_route import A, B, End
from model import group_actions, identity, moves, play, solved, step, undo

D = Path(__file__).resolve().parent / 'results'


def partition(s):
    return tuple(sorted(bytes(i for i in range(24) if s[36+i] == c)
                        for c in set(s[36:])))


def normalizers(half=3):
    # Every reduced word of length <=2*half splits into u inv(v).
    # Its centre partition is preserved iff solved*u and solved*v have
    # the same unlabelled partition of the centre sites.
    levels = [[((), identity)]]
    for _ in range(half):
        levels.append([(w+(m,), step(p, moves[m]))
                       for w,p in levels[-1] for m in range(16)
                       if not w or w[-1] % 8 != m % 8])
    by_partition = defaultdict(list)
    for level in levels:
        for w,p in level:
            by_partition[partition(step(solved,p))].append((w,p))
    best = {}
    for bucket in by_partition.values():
        for u,p in bucket:
            for v,q in bucket:
                w = u + tuple(undo(v))
                a = step(p,inv(q))
                x = step(solved,a)
                if x == solved:
                    continue
                if x not in best or (len(w),w) < (len(best[x][0]),best[x][0]):
                    best[x] = w,a
    return best, len(by_partition), sum(len(b)**2 for b in by_partition.values())


def main():
    start = monotonic()
    best, partitions, pairs = normalizers()
    assert len(best) == 120 and Counter(len(w) for w,a in best.values()) == {6:120}
    plan = json.loads((D/'global-checker-guard-selected-slices.json').read_text())
    reps = [bytes.fromhex(o['representative']) for row in plan['rows']
            for o in row['color_orbits']]
    assert len(reps) == 24 and all(row['side']==0 for row in plan['rows'])
    meta = json.loads((D/'global-checker-shared-six-8x32.json').read_text())
    colors = sorted({solved[i] for i in S[0]})
    src = bytearray(solved)
    for i,v in zip(S[0], bytes(colors[j] for j in bytes.fromhex(meta['fixed_palette']))):
        src[i] = v
    src[24:36] = bytes.fromhex(meta['edge'])
    src = bytes(src)
    group = [(p,c) for p,c in group_actions() if {p[i] for i in S[0]}==set(S[0])]
    assert len(group)==288
    canonical = {}
    for sid,r in enumerate(reps):
        z = bytearray(solved)
        for i,v in zip(S[0],r): z[i]=v
        for gi,(p,c) in enumerate(group):
            r1=bytes(c[z[p[i]]] for i in S[0])
            if r1 in canonical: assert canonical[r1][0]==sid
            else: canonical[r1]=sid,gi
    old={(12,bytes.fromhex(meta['edge']))}
    old.update((r['slice'],bytes.fromhex(r['edge'])) for r in
               json.loads((D/'global-checker-six-transfer.json').read_text())['routes'])
    with gzip.open(D/'global-checker-six-trit-counts.tsv.gz','rt') as f:
        trit_buckets={(int(s),bytes.fromhex(e)) for s,e,*_ in map(str.split,f)}
    assert not old & trit_buckets
    # Every action is a permutation on corners, edge labels and centre labels.
    # Build the actual action on visible states, without assuming corners
    # are individually labelled in the visible state.
    aend,bend=End(A),End(B)
    corners={step(solved[:24],p[:24]):p[:24] for p in bend.core}
    assert len(corners)==11520
    def left(x,a,cmap):
        g=corners[x[:24]]
        corner=step(solved[:24],step(a[:24],g))
        return corner+bytes(a[v] for v in x[24:36])+bytes(cmap[v] for v in x[36:])
    routes=defaultdict(list)
    for x,(w,a) in sorted(best.items()):
        assert play(solved,w)==x
        cmap={solved[i]:x[i] for i in range(36,60)}
        assert len(cmap)==len(set(cmap.values()))==8
        assert all(cmap[solved[i]]==x[i] for i in range(36,60))
        assert left(solved,a,cmap)==x
        r=bytes(cmap[src[i]] for i in S[0])
        sid,gi=canonical[r]
        p,c=group[gi]; pi,ci=inv(p),inv(c)
        e=bytes(a[src[i]] for i in range(24,36))
        ee=bytes(ci[e[pi[i]-24]] for i in range(24,36))
        routes[sid,ee].append((w,a,cmap,pi,ci))
    # The corner left multiplication is bijective on its entire group.
    for rs in routes.values():
        for w,a,cmap,pi,ci in rs:
            images={step(solved[:24],step(a[:24],g)) for g in corners.values()}
            assert len(images)==11520 and images==set(corners)
    fresh=sorted(set(routes)-old-trit_buckets)
    # Choose a single route per bucket, so no overlap is assumed among routes.
    chosen={k:min(v,key=lambda t:(len(t[0]),t[0])) for k,v in routes.items()}
    samples=[]
    with gzip.open(D/'global-checker-shared-six-8x32.tsv.gz','rt') as f:
        for line in f:
            qi,ci,d,ti,*cs=map(int,line.split())
            if d<=17:
                word=[]
                for j,(core,trit) in enumerate(zip(cs,meta['tuples'][ti])):
                    word+=(aend,bend)[j%2].path(81*core+trit)
                assert len(word)==d
                samples.append(word)
                if len(samples)==4: break
    assert len(samples)==4
    replay=0
    for (sid,e), (w,a,cmap,pi,ci) in sorted(chosen.items()):
        for word in samples:
            x=play(solved,word)
            assert x[24:36]==src[24:36] and bytes(x[i] for i in S[0])==bytes(src[i] for i in S[0])
            y=left(x,a,cmap)
            assert y==play(solved,list(w)+word)
            for m in range(16):
                assert left(step(x,moves[m]),a,cmap)==step(y,moves[m])
            z=transform(y,pi,ci)
            sol=rename(pi,undo(list(w)+word))
            assert z[24:36]==e and bytes(z[i] for i in S[0])==reps[sid]
            check(z,sol,23)
            replay+=1
    source=json.loads((D/'global-checker-normalizer-source.json').read_text())
    assert source['executed'] and source['budgets']['23']['states']==118001676
    n=source['budgets']['17']['states']
    stripe=369600*11520
    slice_size=239500800*stripe
    assert all(s==12 for s,e in routes) and len(routes)==78
    transfer=json.loads((D/'global-checker-six-transfer.json').read_text())
    frames=json.loads((D/'global-checker-six-frames.json').read_text())
    trit=json.loads((D/'global-checker-six-trit-transfer.json').read_text())
    prior=frames['diagonal']['states']['23']+transfer['source21']*sum(
        r['slice']==12 for r in transfer['routes'])+trit['states_by_slice']['12'][1]
    combined=prior+len(fresh)*n
    assert combined<=slice_size
    result=dict(normalizer_actions=len(best), minimum_cost_histogram=dict(Counter(len(w) for w,a in best.values())),
        partitions=partitions, matching_half_pairs=pairs, named_slice=12,
        distinct_edge_buckets=len(routes), multiplicity_histogram=dict(sorted(Counter(map(len,routes.values())).items())),
        old_source_and_six_transfer_buckets=len(set(routes)&old), fresh_buckets=len(fresh),
        trit_bucket_intersection=len(set(routes)&trit_buckets),
        source17=n, source23=source['budgets']['23']['states'], selected_fresh_states=len(fresh)*n,
        selected_all_states=len(routes)*n, all_bucket_capacity=len(routes)*stripe,
        named_slice_size=slice_size, fresh_fraction_of_slice=len(fresh)*n/slice_size,
        selected_slice12_prior=prior,selected_slice12_union=combined,
        selected_slice12_uncovered=slice_size-combined,
        dual_replays=replay, commutation_checks=replay*16,
        source_sha256=hashlib.sha256((D/'global-checker-normalizer-source.json').read_bytes()).hexdigest(),
        seconds=round(monotonic()-start,3),
        scope='One chosen six-turn normalizer per literal bucket, source diagonal atlas <=17; '
              'exact disjoint union within these buckets. Fresh excludes source, six-transfer and '
              'trit-transfer buckets, not all historical inventories. No whole slice; other routes not excluded.',
        routes=[dict(slice=s,edge=e.hex(),word=list(chosen[s,e][0])) for s,e in sorted(routes)])
    (D/'global-checker-normalizer.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='routes'},indent=2))


if __name__=='__main__': main()
