"""Upper gate for ALL <=8-turn left normalizers of the frozen source stripe.

No enumeration of source endpoints or target states. Each normalizer image
has at most the number of source endpoints affordable at its cost. Use the
looser <=17 source union for every nonidentity action. This deliberately
overcounts overlapping images and ignores the increased price at 7/8.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
from time import monotonic
from global_checker_normalizer import normalizers, D
from global_checker_guard_slice_seeds import S, inv
from model import group_actions, solved


def main():
    start=monotonic()
    best,parts,pairs=normalizers(4)
    meta=json.loads((D/'global-checker-shared-six-8x32.json').read_text())
    source=json.loads((D/'global-checker-normalizer-source.json').read_text())
    n=source['budgets']['17']['states']
    reps=[bytes.fromhex(o['representative']) for row in
          json.loads((D/'global-checker-guard-selected-slices.json').read_text())['rows']
          for o in row['color_orbits']]
    colors=sorted({solved[i] for i in S[0]})
    src=bytearray(solved)
    for i,v in zip(S[0],bytes(colors[j] for j in bytes.fromhex(meta['fixed_palette']))):
        src[i]=v
    src[24:36]=bytes.fromhex(meta['edge'])
    group=[(p,c) for p,c in group_actions() if {p[i] for i in S[0]}==set(S[0])]
    canonical={}
    for sid,r in enumerate(reps):
        z=bytearray(solved)
        for i,v in zip(S[0],r):z[i]=v
        for gi,(p,c) in enumerate(group):
            rr=bytes(c[z[p[i]]] for i in S[0])
            assert rr not in canonical
            canonical[rr]=sid,gi
    bins=defaultdict(set);hist=Counter(); matched=0
    for x,(w,a) in best.items():
        cmap={solved[i]:x[i] for i in range(36,60)}
        assert len(cmap)==len(set(cmap.values()))==8
        rr=bytes(cmap[src[i]] for i in S[0])
        if rr not in canonical:continue
        sid,gi=canonical[rr]
        p,c=group[gi];pi,ci=inv(p),inv(c)
        e=bytes(a[src[i]] for i in range(24,36))
        ee=bytes(ci[e[pi[i]-24]] for i in range(24,36))
        bins[sid,ee].add(x)
        hist[len(w)]+=1;matched+=1
    # Identity normalizer adds the original stripe. All other visible
    # normalizer actions of <=8 cost >=6 and hence source price <=17.
    assert min(len(w) for w,a in best.values())==6
    assert source['minimum_diagonal_price']<=17
    stripe=369600*11520
    upper=stripe+sum(min(stripe,len(xs)*n) for xs in bins.values())
    result=dict(half_depth=4,center_partitions=parts,matching_half_pairs=pairs,
        nonidentity_actions=len(best),actions_by_min_cost=dict(sorted(Counter(len(w) for w,a in best.values()).items())),
        matched_actions=matched,matched_by_cost=dict(sorted(hist.items())),
        literal_named_buckets=len(bins),buckets_by_slice=dict(sorted(Counter(s for s,e in bins).items())),
        source17=n,source_minimum=source['minimum_diagonal_price'],
        upper_in_named_slices=upper,upper_source_identity_plus_nonidentity_actions=stripe+matched*n,
        upper_all_paired_symmetry_images=576*(stripe+len(best)*n),
        slice_population=239500800*stripe,seconds=round(monotonic()-start,3),
        scope='Frame-zero frozen diagonal source; normalizer length <=8, side-preserving paired canonicalization. '
              'Upper counts the entire original stripe, charges only 6 for every nonidentity action, '
              'and counts overlaps generously. The all-paired-symmetry bound also allows side swaps, '
              'by counting every image before restricting to a named slice. '
              'No bound on longer normalizers or other sources.')
    (D/'global-checker-normalizer-capacity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
