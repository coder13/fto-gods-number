"""Optimistic test for fixed-trit ties at remaining B budgets 7 and 8."""
from global_checker_all_stripes import *
from global_checker_stabilizer_rows import catalog,S


EVERY=sum(1<<(81*i) for i in range(11))
SUFFIX=[EVERY&~((1<<(81*d))-1) for d in range(12)]
def main():
    start=perf_counter()
    bg=bank(B)
    tips=(0x130a07110e03170801150c05).to_bytes(12,'little')
    def code(p):return sum(tips.index(p[j])<<(4*i) for i,j in enumerate(tips))
    bridge=(ROOT/'lean/Fto/Lower/GlobalCheckerBBridge.lean').read_text()
    flip=int(re.search(r'0x[0-9a-f]{120}',bridge).group(),16).to_bytes(60,'little')[:24]
    def conjugate(c):return mul(mul(flip,c),flip)
    data={v%(1<<48):v>>160 for v in shell()}
    mask={p[:24]:data[code(conjugate(p[:24]))] for p in bg}
    # Independently compute all exact B distances, without assuming
    # that the positive Lean shell masks contain every short action.
    from global_checker_four180 import priced,btrits
    distance,_=priced(B,btrits)
    for i in range(81):
        for p,d in distance(i):
            require((mask[p[:24]]>>i)&EVERY == SUFFIX[d],'exact distances')
    gens=[(moves[b][:24],moves[b+8][:24]) for b in B]
    mass=Counter()
    for x,n,h in catalog(B,S):
        q=[h];seen={h}
        for z in q:
            for g,back in gens:
                new=frozenset(mul(mul(g,a),back) for a in z)
                if new not in seen:seen.add(new);q.append(new)
        require(n%len(q)==0,'equal stabilizer fibres')
        for z in q:mass[z]+=n//len(q)
    require(sum(mass.values())==369600,'palette count')
    print('stabilizers',len(mass),'setup',perf_counter()-start,flush=True)
    # Side-preserving physical conjugation permutes trits and preserves length.
    from global_checker_stripe_symmetry import preserves,group_actions
    side=[(p,c) for p,c in group_actions() if preserves(p)]
    lookup={p[:24]:p for p in bg}
    owner={}
    hist=Counter()
    for h in mass:
        if h in owner:continue
        for p,c in side:
            b=inv(p)
            k=frozenset(mul(mul(b,lookup[a]),p)[:24] for a in h)
            require(k in mass and k not in owner or owner.get(k)==h,'conjugate')
            owner[k]=h
    for h,m in mass.items():hist[owner[h]]+=m
    print('priced types',len(hist))
    for d in (7,8,9):
        full=(1<<81)-1
        totals=Counter()
        for h,m in hist.items():
            gaps=0
            for c in mask:
                v=0
                for a in h:
                    v|=(mask[mul(a,c)]>>(81*d))&full
                    if v==full:break
                gaps+=81-v.bit_count()
            totals[len(h),gaps]+=m
        # Check every actual stabilizer without conjugacy reduction.
        # One missing corner/trit refutes completion. Positives test all.
        passed=0;counts=Counter()
        for h,m in mass.items():
            ok=True
            for c in mask:
                v=0
                for a in h:
                    v|=(mask[mul(a,c)]>>(81*d))&full
                    if v==full:break
                if v!=full:
                    ok=False
                    break
            if ok:counts[len(h)]+=m;passed+=m
        require(passed==sum(m for (_,n),m in totals.items() if n==0),'independent test')
        print('budget',d,'passing',passed,'by order',counts,'minimum holes',min(n for _,n in totals),
              'weighted holes',sum(n*m for (_,n),m in totals.items()),'time',perf_counter()-start)
if __name__=='__main__':main()
