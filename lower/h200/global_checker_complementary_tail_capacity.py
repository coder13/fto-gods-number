"""Price a shorter-tail common-prefix template without listing long paths.

Counts same-face-normalized words q for which frame*q fixes the original
three-cycle. These are word counts, hence upper bounds on distinct blocks.
"""
from collections import Counter
from hashlib import sha256
import json
from time import monotonic

from global_checker_guard_slice_seeds import ROOT
from global_checker_interleaved_fiber import inv,mul
from global_checker_route import B,End
from model import frames,identity,moves,play,undo
from global_checker_index_trace import reduce_prefix


def main():
    start=monotonic()
    path=ROOT/'results/global-checker-complementary-stripe.json'
    data=json.loads(path.read_text())
    vpath=ROOT/'results/global-checker-complementary-tail-variants.json'
    variants=json.loads(vpath.read_text())['variants']
    v=min(variants,key=lambda r:(r['length'],r['misses_9_9']))
    d=tuple(int(c,16) for c in v['tail'])
    hp=bytes.fromhex(v['offset'])
    h=bytes.fromhex(data['relative_action'])
    words=[reduce_prefix((0,)+tuple(undo([int(c,16) for c in e['solution']])))
           for e in data['entries']]
    assert words[0][:5]==words[1][:5]
    m,n=words[0][5:7]
    assert words[1][5:7]==(n,m)
    p=play(identity,words[0][-5:]); pp=play(identity,d)
    assert hp==mul(inv(pp),mul(p,mul(h,mul(inv(p),pp))))
    olda,oldb=[play(identity,w[5:]) for w in words]
    a,b=[play(identity,w+d) for w in ((m,n),(n,m))]
    delta=mul(a,mul(hp,inv(b)))
    assert delta==mul(olda,mul(h,inv(oldb)))
    support=tuple(i for i in range(60) if delta[i]!=i)
    assert len(support)==3
    goal=frames[4]
    assert all((f[i]==f[j])==(goal[i]==goal[j])
               for f in frames for i in range(36,60) for j in range(36,60))
    # Read a word backwards: the next generator maps the current triple
    # of sites. Store the last face to enforce same-face reduction.
    layer={(support,-1):1}
    hist=[int(len({goal[i] for i in support})==1)]
    for depth in range(1,9):
        nxt=Counter()
        for (triple,last),count in layer.items():
            for m,p in enumerate(moves):
                if m%8==last:continue
                t=tuple(sorted(p[i] for i in triple))
                nxt[t,m%8]+=count
        layer=nxt
        hist.append(sum(n for (t,_),n in layer.items() if len({goal[i] for i in t})==1))
    end=End(B)
    ci={p[:24]:i for i,p in enumerate(end.core)}
    ti={p[24:36]:i for i,p in enumerate(end.trit)}
    def ix(p):
        c,t=ci[p[:24]],ti[p[24:36]]
        assert mul(end.core[c],end.trit[t])==p
        return 81*c+t
    assert ix(hp)>=0
    hi=inv(hp)
    bad={9:0,10:0}
    for i,d0 in enumerate(end.depth):
        if d0<=9:continue
        c,t=divmod(i,81); u=mul(end.core[c],end.trit[t])
        d1=end.depth[ix(mul(hi,u))]
        for r in bad:
            if d0>r and d1>r:bad[r]+=1
    assert bad[9]==v['misses_9_9']
    # One retained shortest tail per distinct B offset. Price every variant
    # against the same triple-prefix language. Count tuples optimistically
    # even when their resulting B blocks collide.
    per_length={}
    for row in variants:
        hh=bytes.fromhex(row['offset']); hi=inv(hh)
        ix(hh)
        bad10=0
        for i,d0 in enumerate(end.depth):
            if d0<=10:continue
            c,t=divmod(i,81); u=mul(end.core[c],end.trit[t])
            bad10+=end.depth[ix(mul(hi,u))]>10
        per_length.setdefault(row['length'],[]).append((bad10,row['misses_9_9']))
    tuple_cap=single_cap=paired_guaranteed=0
    length_summary=[]
    for length,prices in sorted(per_length.items()):
        n=len(prices)
        single=sum(hist[:max(0,9-length)])*n  # q + 2 + length <= 10
        cost11=hist[9-length]*sum(b10==0 for b10,_ in prices)
        cost12=hist[10-length]*sum(b9==0 for _,b9 in prices)
        possible=sum(hist[:11-length])*n
        tuple_cap+=possible
        single_cap+=single
        paired_guaranteed+=single+cost11+cost12
        length_summary.append(dict(tail_length=length,offsets=n,
            safe_10_10=sum(b10==0 for b10,_ in prices),
            safe_9_9=sum(b9==0 for _,b9 in prices),
            possible_tuples=possible,guaranteed_complete_tuples=single+cost11+cost12))
    k=len(d)+2
    bounds=[]
    for qlen in range(9):
        cost=qlen+k
        if cost+11<=21:guaranteed=933120
        elif cost<=12:guaranteed=933120-bad[21-cost]
        else:guaranteed=None
        bounds.append(dict(prefix_length=qlen,normalized_words=hist[qlen],
                           entry_cost_upper=cost,guaranteed_states_per_block=guaranteed))
    return dict(input_sha256=sha256(path.read_bytes()).hexdigest(),tail=list(d),
        tail_cost=k-2,relative_offset=hp.hex(),support=support,
        misses_by_equal_radius=bad,counts_by_exact_prefix_length=bounds,
        retained_tail_summary=length_summary,
        optimistic_tuple_bound=tuple_cap,
        guaranteed_complete_tuple_count=paired_guaranteed,
        single_entry_complete_tuple_count=single_cap,
        all_frames_symmetries_state_upper=tuple_cap*12*576*933120,
        cumulative_through8=sum(hist),
        seconds=round(monotonic()-start,3),
        scope='Counts normalized words, not distinct states or blocks. For the '
              'selected shorter tail, any qualifying prefix of length ≤6 gives '
              'one entry costing ≤10 and hence a complete block at 21. At length '
              '7 or 8 the paired route and offset costs must be charged. '
              'The selected prefix constraint is sufficient, not necessary for '
              'the single-entry route. No global novelty is claimed.')

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
