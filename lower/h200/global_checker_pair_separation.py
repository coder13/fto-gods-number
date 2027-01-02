"""Disjoint checkerboard patches under the same edge signature."""
from collections import Counter,defaultdict
from global_checker_near_rectangle import generate,product,signature,play,solved,trits,A,B,require
from global_checker_near_membership import marks
from model import moves,rotations,ROOT

PAIRS=((36,42),(37,52),(38,41),(39,51),(40,43),(44,53))
def key(s):
    return tuple(sorted(tuple(sorted((s[i],s[j]))) for i,j in PAIRS))

def scan():
    for m in B:
        require(key(moves[m])==key(bytes(range(60))),'pairs')
    require(all(key(r)==PAIRS for r in rotations),"frames")
    pinned={}
    buckets=defaultdict(dict)
    for *w,a in generate():
        x=play(solved,w+trits(a))
        pinned[signature(x)]=x[24:36],key(x)
        buckets[signature(x)][key(x)]=(*w,a)
    for faces in ((B,B,B),(A,B,B),(A,A,B),(B,A,B)):
        for w in product(*[list(f)+[m+8 for m in f] for f in faces]):
            s=play(solved,w)
            if len(set(marks(s)))<12:continue
            for a in range(81):
                x=play(s,trits(a))
                k=signature(x)
                if k in pinned:
                    buckets[k].setdefault(key(x),(*w,a))
    require(all(pinned[k][1] in buckets[k] for k in pinned),'inclusion')
    return pinned,buckets

if __name__=='__main__':
    pinned,buckets=scan()
    print(Counter(map(len,buckets.values())),sum(map(len,buckets.values())))
    k=max(buckets,key=lambda k:len(buckets[k]))
    print(k,list(buckets[k].values())[:10])
    stamp=lambda pairs:sum(8**(i+j-72) for i,j in pairs)
    require(all(len({stamp(p) for p in z})==len(z) for z in buckets.values()),'code collision')
    rows=list(buckets[k].values())
    require(len(rows)==12,'12 expected')
    n=sum(map(len,buckets.values()))
    print('native total',n*11519*933088,'increment',(n-len(pinned))*11519*933088)
    data=',\n  '.join('⟨'+','.join(map(str,row))+'⟩' for row in rows)
    (ROOT/'lean/Fto/Lower/NearPairSample.lean').write_text(f'''import Fto.Lower.NearPair
namespace Fto.Lower.NearPair
open NearRectangle
set_option maxRecDepth 8192
set_option maxHeartbeats 2000000
def panel : List Input := [
  {data}]

theorem common : ∀ i ∈ panel, label i = {k} := by
  exact fun i h => of_decide_eq_true (List.all_eq_true.mp
    (by decide +kernel : panel.all (fun t => decide (label t = {k})) = true) i h)

theorem twelve : RegionMass.HasMass (area panel) {12*11519*933088} ∧ RegionMass.Sound (area panel) 23 := by
  apply joint
  · exact fun i h => of_decide_eq_true (List.all_eq_true.mp
      (by decide +kernel : panel.all (fun t => decide (valid t)) = true) i h)
  · decide +kernel

#print axioms common
#print axioms twelve
end Fto.Lower.NearPair
''')

    # Relax every arrangement to an arbitrary matching of the twelve colours.
    def patterns(x):
        if not x:
            yield ()
            return
        for j in range(1,len(x)):
            for h in patterns(x[1:j]+x[j+1:]):
                yield tuple(sorted(((x[0],x[j]),)+h))
    sitesA=sorted(i for pair in PAIRS for i in pair)
    require(all(sorted(m[i] for i in sitesA)==sitesA for m in [*moves,*rotations]),'palette')
    possible=set(patterns(sorted(solved[i] for i in sitesA)))
    require(len(possible)==len(set(map(stamp,possible)))==47,'palette ceiling')
    print('one row per joint key cap',246400*47*11520*933120)
