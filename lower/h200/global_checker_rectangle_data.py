"""Generate 705 disjoint checkerboard rectangles for Lean kernel replay."""
from model import ROOT,play,solved
A=(0,1,2,5)
B=(3,4,7,6)
rings=((29,31,35),(24,27,33),(28,30,32),(25,26,34))
def seed(i):
    return [] if not i else [B[(i-1)%4]+8*((i-1)//4)]
def trits(j):
    return [m+8*(d-1) for k,m in enumerate(A) if (d:=j//3**k%3)]
def signature(s):
    return sum(sum(2**(s[i]-24) for i in t)**3 for t in rings)
def inputs():
    kept={}
    for i in range(9):
        for j in range(81):
            s=play(solved,seed(i)+trits(j))
            kept.setdefault(signature(s),(i,j))
    return [kept[x] for x in sorted(kept)]
if __name__=='__main__':
    rows=inputs()
    assert len(rows)==705
    chunks=[','.join(f'({a},{b})' for a,b in rows[i:i+12]) for i in range(0,len(rows),12)]
    (ROOT/'lean/Fto/Lower/RectangleData.lean').write_text('''import Fto.Lower.RectangleInputs
namespace Fto.Lower.CheckerRectangle
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

def rows : List Input := [
  '''+',\n  '.join(chunks)+''']

theorem result : RegionMass.HasMass (area rows) 7578427392000 ∧ RegionMass.Sound (area rows) 23 :=
  compile rows (by decide +kernel)

#print axioms result
end Fto.Lower.CheckerRectangle
''')
