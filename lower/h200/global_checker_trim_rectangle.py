"""Restore two-turn openings by omitting one corner action per unsafe offset."""
from global_checker_double_rectangle import selected, EXCLUDED, ROOT, seed, trits, signature, play, solved, require
from global_checker_rectangle_membership import Matcher, A, identity, step, inv, btrits, rotations
from random import Random

def opening(p):return seed(p[0])+seed(p[1])

def inputs():
    rows={signature(play(solved,opening((i,j))+trits(a))):((i,j),a) for i,j,a in selected()}
    for i in range(1,9):
        for j in range(1,9):
            for a in sorted(EXCLUDED):
                rows.setdefault(signature(play(solved,opening((i,j))+trits(a))),((i,j),a))
    return [rows[k] for k in sorted(rows)]

def trimmed(p,a):return p[1]!=0 and a in EXCLUDED

def exception(a):
    shifts=[] if a in {44,50,52,68,70,76} else [0,1,0,1,3,5,2,4,3]
    return play(identity,[A[k%4]+8*(k//4) for k in shifts])[:24]

class Trimmed(Matcher):
    def __init__(self):super().__init__(inputs(),opening)
    def match(self,s):
        hit=super().match(s)
        if hit:
            p,a,g,*_=hit
            if trimmed(p,a) and play(g,trits(a))[:24]==exception(a):return None
        return hit

def controls():
    m=Trimmed()
    lookup={p[:24]:p for p in m.a}
    rnd=Random(180)
    bad=0
    for p,a in inputs():
        tr=play(identity,trits(a))
        key=step(exception(a),inv(tr)[:24])
        for g in [lookup[key],rnd.choice(m.a)]:
            b,k,r=rnd.choice(m.b),rnd.randrange(81),rnd.randrange(12)
            u=play(step(play(solved,opening(p)),g),trits(a))
            s=step(play(step(u,b),btrits(k)),rotations[r])
            expect=(p,a,g,b,k,r)
            require(Matcher.match(m,s)==expect,'unfiltered recovery')
            deny=trimmed(p,a) and g==lookup[key]
            require(m.match(s)==(None if deny else expect),'exception guard')
            bad+=deny
    print('control decisions',2*len(m.rows),'omitted',bad)

if __name__=='__main__':
    rows=inputs()
    blocks=sum(11520-trimmed(p,a) for p,a in rows)
    mass=blocks*933120
    print(len(rows),blocks,mass,mass-18155977113600)
    controls()
    chunks=[','.join(f'(({i},{j}),{a})' for (i,j),a in rows[k:k+8]) for k in range(0,len(rows),8)]
    (ROOT/'lean/Fto/Lower/TrimRectangleData.lean').write_text('''import Fto.Lower.TrimUnion
namespace Fto.Lower.CheckerRectangle.Trim
set_option maxRecDepth 32000
set_option maxHeartbeats 6000000

def rows : List Double.Input := [
  '''+',\n  '.join(chunks)+''']

theorem result : RegionMass.HasMass (area rows) '''+str(mass)+''' ∧ RegionMass.Sound (area rows) 23 := by
  have h := compile rows (by decide +kernel)
  rw [show count rows = '''+str(blocks)+''' by decide +kernel] at h
  exact h

theorem extendsArea : ∀ n, Double.area Double.rows n → area rows n :=
  contains rows (by decide +kernel)

theorem remainder : RegionMass.HasMass (fun n => RegionMass.domain n ∧ ¬area rows n) '''+str(31408133379194880000000-mass)+''' :=
  (RegionMass.residual result.1 result.2).1

#print axioms result
#print axioms extendsArea
#print axioms remainder
end Fto.Lower.CheckerRectangle.Trim
''')
