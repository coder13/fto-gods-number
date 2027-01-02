"""Exhaustive small-budget check of the setup-tail reduction."""
from global_checker_interrupt_trim import forbidden, mul, prefix_counts
from global_checker_route import A,B
from model import identity, moves, solved, allow, require


def suffixes(side,budget):
    other=set(range(8))-set(side)
    out={solved:0}
    def visit(p,n,used):
        out[p]=min(out.get(p,99),n)
        if n==budget:return
        for m in range(16):
            v=m%8 in other
            if not (used and v): visit(mul(p,moves[m]),n+1,used or v)
    visit(solved,0,False)
    return out


def test(side):
    total,setup=4,2
    suffix=suffixes(side,total)
    patterns,_=forbidden(side,3)
    # Each suffix colouring may arise from a different permutation, so
    # apply the setup to the colouring only after generating the suffix.
    full=set();reduced=set()
    def visit(word,p):
        for s,d in suffix.items():
            if len(word)+d<=total:
                # word is the setup in solving order. From solved its
                # inverse is applied after the suffix.
                inverse=bytes(p.index(i) for i in identity)
                y=mul(s,inverse)
                full.add(y)
                normal=all(allow[16*a+b] for a,b in zip(word,word[1:]))
                removable=any(word[-len(t):]==t for t in patterns if len(t)<=len(word))
                if normal and not removable: reduced.add(y)
        if len(word)==setup:return
        for m in range(16):visit(word+(m,),mul(p,moves[m]))
    visit((),identity)
    require(full==reduced,'trim changed reachable colourings')
    counts,_=prefix_counts(patterns,setup)
    brute=[]
    for n in range(setup+1):
        from itertools import product
        brute.append(sum(all(allow[16*a+b] for a,b in zip(w,w[1:])) and
                         not any(w[-len(t):]==t for t in patterns if len(t)<=len(w))
                         for w in product(range(16),repeat=n)))
    require(counts==brute,'prefix automaton count')
    return len(full)


def test_rules():
    import gzip
    from pathlib import Path
    from global_checker_shortlex import verify
    path=Path(__file__).parent/'results/family-wave/shortlex-rules-depth6.txt.gz'
    with gzip.open(path,'rt') as f: rules=dict(line.split() for line in f)
    verify(rules)
    avoid={tuple(int(c,16) for c in w) for w in rules}
    patterns,_=forbidden(B,3)
    counts,_=prefix_counts(patterns,5,avoid)
    brute=[0]*6
    def visit(w):
        if any(w[-len(t):]==t for t in patterns if len(t)<=len(w)):
            pass
        else: brute[len(w)]+=1
        if len(w)==5:return
        for m in range(16):
            v=w+(m,)
            if w and not allow[16*w[-1]+m]:continue
            if any(v[-k:] in avoid for k in (5,6) if k<=len(v)):continue
            visit(v)
    visit(())
    require(counts==brute,'shortlex automaton count')


if __name__=='__main__':
    print('Exact small-budget unions preserved:',test(A),test(B))
    test_rules()
    print('Shortlex automaton matches direct depth-five count')
