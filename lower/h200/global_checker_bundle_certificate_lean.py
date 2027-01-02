from pathlib import Path
import json
rows=json.loads(Path('results/global-checker-bundle-prices.json').read_text())
print('''import Fto.Lower.GlobalCheckerCells
namespace Fto.Lower.BundlePrices
open Fto.Lower.GlobalCheckerCells Fto.Lower.GlobalFrontierOverlap
def weight (p : Nat × Nat) := p.1 * p.2
def shortfall (t : Nat) (p : Nat × Nat) := (t-p.1)*p.2
def below (t : Nat) (p : Nat × Nat) := if p.1 < t then p.2 else 0
def size (p : Nat × Nat) := p.2
''')
for i,r in enumerate(rows):
    h=','.join(f'({a},{b})' for a,b in r['histogram'])
    print(f'''def hist{i} : List (Nat × Nat) := [{h}]
theorem cert{i} : (hist{i}.map size).sum = 960 ∧
    (hist{i}.map (shortfall {r["t"]})).sum = {r["deficit"]} ∧
    {r["q"]} ≤ {r["n"]} * ((hist{i}.map (below {r["t"]+1})).sum) ∧
    {r["paid"]} + {r["n"]} * {r["deficit"]} = {r["q"]} * {r["t"]} := by
  decide +kernel''')
print('''
/-- Threshold pricing applies to any selected occurrences of the
    supplied orbit prices, with multiplicity. -/
theorem threshold {X : Type} (xs : List X) (w : X → Nat)
    (take : X → Bool) (t q paid deficit : Nat)
    (selected : total xs (fun i => if take i then t else 0) = q*t)
    (cost : total xs (fun i => if take i then w i else 0) = paid)
    (loss : total xs (fun i => t-w i) = deficit) :
    q*t ≤ paid + deficit := by
  have h := price xs w take t
  rw [selected, cost, loss] at h
  exact h

#print axioms cert17
#print axioms threshold
end Fto.Lower.BundlePrices''')
