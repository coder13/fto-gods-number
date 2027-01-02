"""Preserve all earlier rectangles first, then add safe two-turn starts."""
from global_checker_rectangle_data import ROOT,seed,trits,inputs,signature,play,solved
from model import require

EXCLUDED={44,50,52,68,70,76,4,5,7,8,10,11,12,15,19,20,21,24,28,29,30,33,36,40,45,55,56,57,60,63,72,80}

def selected():
    rows={}
    for i,a in inputs():
        rows[signature(play(solved,seed(i)+trits(a)))]=(i,0,a)
    require(len(rows)==705,'original')
    for i in range(1,9):
        for j in range(1,9):
            for a in sorted(set(range(81))-EXCLUDED):
                x=play(solved,seed(i)+seed(j)+trits(a))
                rows.setdefault(signature(x),(i,j,a))
    return [rows[k] for k in sorted(rows)]

if __name__=='__main__':
    rows=selected()
    n=len(rows)*11520*933120
    print(len(rows),n)
    chunks=[','.join(f'(({i},{j}),{a})' for i,j,a in rows[k:k+8]) for k in range(0,len(rows),8)]
    (ROOT/'lean/Fto/Lower/DoubleRectangleData.lean').write_text('''import Fto.Lower.DoubleRectangle
namespace Fto.Lower.CheckerRectangle.Double
set_option maxRecDepth 24000
set_option maxHeartbeats 4000000

def rows : List Input := [
  '''+',\n  '.join(chunks)+''']

theorem result : RegionMass.HasMass (area rows) '''+str(n)+''' ∧ RegionMass.Sound (area rows) 23 :=
  compile rows (by decide +kernel) (by decide +kernel)

theorem remainder : RegionMass.HasMass (fun n => RegionMass.domain n ∧ ¬area rows n) '''+str(31408133379194880000000-n)+''' :=
  (RegionMass.residual result.1 result.2).1

#print axioms result
#print axioms remainder
end Fto.Lower.CheckerRectangle.Double
''')
    from global_checker_rectangle_membership import test
    require([(i,a) for i,j,a in rows if j==0]==inputs(),'original sublist')
    test([((i,j),a) for i,j,a in rows],lambda p:seed(p[0])+seed(p[1]))
