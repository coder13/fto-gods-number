"""Use three opening moves and two sparse checkerboard finishes."""
from itertools import product
from global_checker_trim_rectangle import inputs,opening,signature,solved,play,trits,ROOT,require,A
from global_checker_rectangle_membership import B,sites

def generate():
    prior={signature(play(solved,opening(p)+trits(a))) for p,a in inputs()}
    require(len(prior)==2379,'previous region')
    rows={}
    for faces in ((B,B,B),(A,B,B),(A,A,B),(B,A,B)):
        for w in product(*[list(f)+[m+8 for m in f] for f in faces]):
            s=play(solved,w)
            if len({(s[sites[i]],s[sites[0x840b132a6579>>4*i&15]]) for i in range(12)})!=12:continue
            for a in range(81):
                k=signature(play(s,trits(a)))
                if k not in prior:rows.setdefault(k,(*w,a))
    return [rows[k] for k in sorted(rows)]

if __name__=='__main__':
    all_rows=generate()
    require(len(all_rows)==4629,"native census")
    rows=all_rows[:512]
    print(len(rows),len(set(x[:3] for x in all_rows)),len(rows)*11519*933088)
    def fmt(row):return '⟨'+','.join(map(str,row))+'⟩'
    openings=sorted(set(x[:3] for x in all_rows))
    require(len(openings)==104,'opening bank')
    indices=[(openings.index(x[:3]),x[3]) for x in rows]
    chunks=[','.join(map(fmt,indices[k:k+8])) for k in range(0,len(rows),8)]
    (ROOT/'lean/Fto/Lower/NearRectangleData.lean').write_text('''import Fto.Lower.NearRectangle
namespace Fto.Lower.NearRectangle
set_option maxRecDepth 40000
set_option maxHeartbeats 8000000

instance : Inhabited Input := ⟨⟨0,0,0,0⟩⟩
def bank : Array Input := #[
  '''+',\n  '.join(fmt(x+(0,)) for x in openings)+''']
def build (p : Fin 104 × Algebra.Edge) : Input :=
  {bank[p.1.val]! with a := p.2}
def codes : List (Fin 104 × Algebra.Edge) := [
  '''+',\n  '.join(chunks)+''']

def rows := codes.map build
theorem approved : ∀ i ∈ rows, valid i := by
  have checked : ∀ k : Fin 104, valid (bank[k.val]!) := by decide +kernel
  intro i hi
  obtain ⟨k,_,rfl⟩ := List.mem_map.mp hi
  exact checked k.1

theorem result : RegionMass.HasMass (area rows) '''+str(len(rows)*11519*933088)+''' ∧ RegionMass.Sound (area rows) 23 :=
  compile rows approved ((CheckerRectangle.strict _ (by decide +kernel : CheckerRectangle.sorted (rows.map label) = true)).imp (fun h => Nat.ne_of_lt h))

#print axioms result
end Fto.Lower.NearRectangle
''')
