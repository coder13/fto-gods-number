from pathlib import Path
import json
r=json.loads(Path('results/global-checker-line-cross-gain.json').read_text())
assert len(r['cert'])==234
print('''import Fto.Model
namespace Fto.Lower.PaletteCrossGain
set_option maxHeartbeats 200000000
def isA (m : Move) : Bool := [0,1,2,5].contains (m.val % 8)
def agree (x : Nat) (a b : Move) : Bool :=
  (List.range 12).all fun j =>
    let i := Fin.ofNat 60 (24+j)
    let e := fun z : Site => Fin.ofNat 60 ((x >>> (8*(z.val-24))) % 256)
    src a (e i) == e (src b i)
def test (r : Nat × Move × Move × Move × Move) : Bool :=
  let (x,a,b,c,d) := r
  isA a && !isA b && !isA c && isA d && agree x a b && agree x c d
''')
for i in range(0,234,18):
    rows=',\n'.join('  (0x%x,%d,%d,%d,%d)'%tuple(x) for x in r['cert'][i:i+18])
    print(f'''def rows{i} : List (Nat × Move × Move × Move × Move) := [
{rows}]
theorem checked{i} : rows{i}.all test = true := by decide +kernel
#print axioms checked{i}''')
print('''theorem combined (prior extra total : Nat)
    (h : 114911991775384094950 ≤ prior) (k : 697711362600 ≤ extra)
    (disjoint : prior + extra ≤ total) : 114911992473095457550 ≤ total := by omega
#print axioms combined
end Fto.Lower.PaletteCrossGain''')
