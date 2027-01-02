"""Price the 67 swap-template orbits using a triple-position DP."""
from collections import Counter
from hashlib import sha256
from time import monotonic
import json

from global_checker_guard_slice_seeds import ROOT,transform
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from model import frames,group_actions,identity,moves,play,solved


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-swap-orbits.json'
    data=json.loads(path.read_text())
    end=End(B)
    ci={p[:24]:i for i,p in enumerate(end.core)}
    ti={p[24:36]:i for i,p in enumerate(end.trit)}
    def ix(p):
        c,t=ci[p[:24]],ti[p[24:36]]
        assert mul(end.core[c],end.trit[t])==p
        return 81*c+t
    miss9=[mul(end.core[c],end.trit[t]) for c in range(11520) for t in range(81)
           if end.depth[81*c+t]>9]
    miss10=[u for u in miss9 if end.depth[ix(u)]>10]
    # All goal frames have the same equality pattern on centers.
    assert all((f[i]==f[j])==(solved[i]==solved[j])
               for f in frames for i in range(36,60) for j in range(36,60))
    # Paired actions preserve this pattern up to goal frames.
    for p,c in group_actions():
        z=transform(solved,p,c)
        assert z in frames
    cache={}
    def histogram(support):
        if support in cache:return cache[support]
        layer={(support,-1):1}
        out=[int(len({solved[i] for i in support})==1)]
        for depth in range(1,10):
            nxt=Counter()
            for (triple,last),count in layer.items():
                for m,p in enumerate(moves):
                    if m%8==last:continue
                    t=tuple(sorted(p[i] for i in triple))
                    nxt[t,m%8]+=count
            layer=nxt
            out.append(sum(n for (t,_),n in layer.items() if len({solved[i] for i in t})==1))
        cache[support]=out
        return out
    total=guaranteed=single=0
    summaries=[]
    for row in data['representatives']:
        w=row['word']; l=row['tail_length']
        a=play(identity,w)
        b=play(identity,[w[1],w[0],*w[2:]])
        h=bytes.fromhex(row['offset'])
        delta=mul(a,mul(h,inv(b)))
        support=tuple(i for i in range(60) if delta[i]!=i)
        assert list(support)==row['support'] and len(support)==3
        hist=histogram(support)
        hi=inv(h)
        assert not any(end.depth[ix(mul(hi,u))]>10 for u in miss10)
        bad9=sum(end.depth[ix(mul(hi,u))]>9 for u in miss9)
        n=row['size']
        # Nominal entry cost is |q|+2+l. Count all words, not distinct blocks.
        single_n=sum(hist[:9-l])
        full_n=single_n+hist[9-l]+(hist[10-l] if bad9==0 else 0)
        possible=sum(hist[:11-l])
        total+=n*possible;guaranteed+=n*full_n;single+=n*single_n
        summaries.append(dict(orbit_size=n,tail_length=l,bad9=bad9,
            possible_words=possible,guaranteed_complete_words=full_n,
            single_entry_complete_words=single_n))
    # Both side orders are allowed by transporting the B construction
    # through a side-swapping paired action. Twelve frames are overcounted.
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),
        template_orbits=len(summaries),unordered_B_templates=sum(r['orbit_size'] for r in summaries),
        optimistic_word_template_tuples=total,guaranteed_complete_tuples=guaranteed,
        single_entry_complete_tuples=single,
        all_frames_both_sides_state_upper=total*12*2*933120,
        representative_summaries=summaries,seconds=round(monotonic()-start,3),
        scope='Nominally charged |q|+2+|t|≤12, 3-cycle invariant, '
              '≤2-tail swapped-turn templates. Counts tuples with multiplicity; '
              'no union or full-slice guarantee. Symmetry orbits already include '
              'all 288 B-preserving actions. Side swap and 12 frames overcount.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
