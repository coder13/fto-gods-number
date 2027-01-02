"""Count nearest transported monochrome guards without enumerating full states.

A palette is a partition of 12 sites into four triples. Each unordered
partition has 4! colour assignments. Moves permute the sites.
"""
from collections import Counter, deque
from itertools import combinations
from model import moves, group_actions

B = {3, 4, 6, 7}
S = [set(i for f in faces for i in range(36+3*f, 39+3*f))
     for faces in (B, set(range(8))-B)]
assert len(S[0]) == len(S[1]) == 12 and not S[0] & S[1]
assert all({p[i] for i in s} == s for p in moves for s in S)
def mul(x,y): return y.translate(x+bytes(196))
def inv(x): return bytes(x.index(i) for i in range(60))
def image(p,t): return tuple(sorted(p[i] for i in t))
seeds = [set(),set()]
for p,c in group_actions():
    pi=inv(p)
    side={moves.index(mul(mul(p,moves[k]),pi))%8 for k in B}
    assert side in (B,set(range(8))-B)
    t=image(p,(41,43,51))
    j=next(j for j,s in enumerate(S) if set(t)<=s)
    seeds[j].add(t)
assert all(len(s)==12 for s in seeds)
def partitions(s):
    if not s:
        yield ()
        return
    a=min(s)
    for b,c in combinations(sorted(s-{a}),2):
        t=(a,b,c)
        for rest in partitions(s-set(t)):
            yield (t,)+rest
hist=[]
for s,seed in zip(S,seeds):
    distance={t:0 for t in seed}
    queue=deque(seed)
    while queue:
        t=queue.popleft()
        for p in moves:
            v=image(p,t)
            if v not in distance:
                distance[v]=distance[t]+1
                queue.append(v)
    assert len(distance)==220 and max(distance.values())==3
    counts=Counter()
    for part in partitions(s):
        assert len(set(part))==4 and set().union(*map(set,part))==s
        counts[min(distance[t] for t in part)]+=24
    assert sum(counts.values())==369600
    hist.append([counts[j] for j in range(4)])
# The two palettes are independent in the legal-product census. The cost
# to hit either guard is the smaller of the two individual costs.
assert hist[0]==hist[1]
n=369600
either=[n*n-(n-sum(hist[0][:j+1]))*(n-sum(hist[1][:j+1]))
        for j in range(4)]
print("single-side nearest guard costs 0..3:",hist)
print("either-side cumulative palette pairs:",either,"of",n*n)
print("scope: centre projection only; no solved-to-guard cost is supplied")

# For every palette, record which of the identity and 16 signed moves
# place at least one seed triple in a monochrome set. A palette pair's
# mask is the bitwise union. Compute its histogram by OR convolution.
from fractions import Fraction
M=1<<17
mask_hist=[]
for s,seed in zip(S,seeds):
    moved=[seed]+[{image(p,t) for t in seed} for p in moves]
    counts=Counter()
    for part in partitions(s):
        mono=set(part)
        mask=sum(1<<j for j,ts in enumerate(moved) if mono & ts)
        counts[mask]+=24
    mask_hist.append(counts)
def zeta(a,sign):
    a=a[:]
    for bit in range(17):
        step=1<<bit
        for start in range(0,M,2*step):
            for j in range(start+step,start+2*step):
                a[j]+=sign*a[j-step]
    return a
v=[zeta([h.get(i,0) for i in range(M)],1) for h in mask_hist]
joint=zeta([a*b for a,b in zip(*v)],-1)
assert min(joint)>=0 and sum(joint)==n*n
assert sum(v for i,v in enumerate(joint) if i&1)==either[0]
inside=Counter(); outside=Counter()
for mask,count in enumerate(joint):
    if mask&1:
        inside[17-mask.bit_count()]+=count  # exits from a guard to nonguards
    else:
        outside[mask.bit_count()]+=count  # entries from a nonguard to guards
assert sum(k*v for k,v in inside.items())==sum(k*v for k,v in outside.items())
K=sum(inside.values())
def lift_bound(bad):
    # The unknown unsolved guard states may occupy the largest exit-degree
    # buckets. At most this many move-labelled incidences can be lost.
    left=bad; budget=0
    for degree,count in sorted(inside.items(),reverse=True):
        take=min(left,count); budget+=take*degree; left-=take
    assert left==0
    # An unlifted nonguard with positive degree consumes all its incidences.
    missed=outside[0]
    for degree,count in sorted(outside.items()):
        if not degree: continue
        take=min(count,budget//degree)
        missed+=take; budget-=take*degree
    return Fraction(K-bad+n*n-K-missed,n*n)
print("guard states:",K,"of",n*n)
print("guard exit degrees:",sorted(inside.items()))
print("nonguard entry degrees:",sorted(outside.items()))
for pct in (50,75,90,95,99,100):
    bad=(K*(100-pct)+99)//100
    print("if at least",pct,"percent of guards have <=22 solutions,",
          "one-turn lift guarantees >=",float(100*lift_bound(bad)),"percent overall")
for goal in (Fraction(1,10),Fraction(1,2)):
    lo,hi=0,K
    # Largest bad bucket for which the conservative lifted guarantee holds.
    while lo<hi:
        mid=(lo+hi+1)//2
        if lift_bound(mid)>=goal: lo=mid
        else: hi=mid-1
    assert lift_bound(lo)>=goal and (lo==K or lift_bound(lo+1)<goal)
    print("target",str(goal),"requires at least",float(100*Fraction(K-lo,K)),
          "percent of relaxed guard region solved in <=22",
          "under worst-case incidence; bound",float(100*lift_bound(lo)))

# A falsifies the stronger conjecture that every relaxed guard is ≤20.
# Its native 22-turn exclusion is conditional on the complete single-target
# search recorded in A22.json. The 23-turn scramble is replayed here.
from pathlib import Path
import json
from model import solved, play
_,a,word=Path("results/single-target/A.tsv").read_text().split()
a=bytes.fromhex(a); word=[int(c,16) for c in word]
proof=json.loads(Path("results/single-target/A22.json").read_text())["result"]
assert proof["depth"]==22 and proof["completed"]==416888
assert proof["status"]=="conditional_exclusion"
assert proof["left"]==proof["declared_left"]==proof["right"]==proof["declared_right"]
assert proof["target"]==a.hex() and proof["scramble"]=="".join(format(m,"x") for m in word)
assert len(word)==23 and play(solved,word)==a
def guard(x):
    return any(len({x[i] for i in t})==1 for seed in seeds for t in seed)
assert not guard(a) and not any(guard(play(a,[m])) for m in range(16))
y=play(a,[0,3])
assert guard(y)
print("A control: native distance 23, nearest relaxed guard 2 (moves 03).")
print("Thus all relaxed guards <=20 would contradict the native A exclusion.")
