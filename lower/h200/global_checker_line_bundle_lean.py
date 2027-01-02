from pathlib import Path
import json
r=json.loads(Path('results/global-checker-line-bundle.json').read_text())
print('''import Fto.Lower.GlobalCheckerCross
namespace Fto.Lower.PaletteBundle
open GlobalFrontierOverlap GlobalCheckerCells

variable {G A I : Type}
theorem transport (d : Data G A I) (w : A) (b : I → Nat)
    (p : I → I) (g c : G) (rho : Nat → Nat)
    (hr : b ∘ d.site g = rho ∘ b) :
    first d w (d.mul g c) = d.app (first d w c) (d.inv g) ∧
    second d b (d.mul g c) p = rho ∘ second d b c p := by
  constructor
  · rw [first,first,d.invert,d.right]
  · funext i
    rw [second,second,d.compose]
    exact congrFun hr (d.site c (p i))

theorem free (y : I → Nat) (rho tau : Nat → Nat)
    (diff : ∃ i, rho (y i) ≠ tau (y i)) :
    rho ∘ y ≠ tau ∘ y := by
  obtain ⟨i,hi⟩ := diff
  exact fun h => hi (congrFun h i)
''')
for k in ['normal','selective']:
    print('def '+k+' : List Line := [')
    print(',\n'.join('  ⟨'+','.join(map(str,a[:4]))+'⟩' for a in r[k])+']')
print(f'''
theorem single {{X : Type}} (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ normal, matchesLine r (book r))
    (distinct : total normal (fun r => paid (book r)) ≤ population) :
    {r["single"]} ≤ population := by
  have cert : total normal bound = {r["single"]} := by decide +kernel
  rw [← cert]
  exact priced normal book population counts distinct

theorem bothSides {{X : Type}} (book : Line → Occurrences X)
    (one both overlap hull moment : Nat)
    (counts : ∀ r ∈ selective, matchesLine r (book r))
    (net : total selective (fun r => paid (book r)) + hull ≤ 10*one)
    (entries : 2*one ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (energy : moment ≤ {r["moment"]}) :
    {r["union"]} ≤ both := by
  have cert : total selective bound = {r["net"]} := by decide +kernel
  have h := priced selective book _ counts (Nat.le_refl _)
  rw [cert] at h
  omega

#print axioms transport
#print axioms free
#print axioms single
#print axioms bothSides
end Fto.Lower.PaletteBundle''')
