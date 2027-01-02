import Fto.Lower.GlobalCheckerCross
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

def normal : List Line := [
  ⟨1,960,906992640,0⟩,
  ⟨0,0,0,0⟩,
  ⟨48,46080,906992640,1024⟩,
  ⟨576,548928,906992640,158272⟩,
  ⟨7092,6696060,906988736,13088945⟩,
  ⟨86616,81240080,906672278,557119417⟩,
  ⟨1086264,1018730136,885095348,9866076735⟩,
  ⟨13884059,12995565759,739012334,30491586245⟩,
  ⟨177038067,162891492304,416000054,24701906662⟩]
def selective : List Line := [
  ⟨1,960,8162933760,0⟩,
  ⟨0,0,0,0⟩,
  ⟨48,46080,8162933760,10240⟩,
  ⟨576,548928,8162933760,1582720⟩,
  ⟨7092,6696060,8162894720,130889450⟩,
  ⟨86616,81240080,8159730140,5571194170⟩,
  ⟨1086264,1018730136,7943960840,98651316150⟩,
  ⟨13884059,12995565759,6483130700,304164157740⟩,
  ⟨177038067,162891492304,3289040600,230473048030⟩]

theorem single {X : Type} (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ normal, matchesLine r (book r))
    (distinct : total normal (fun r => paid (book r)) ≤ population) :
    73541407898602447685 ≤ population := by
  have cert : total normal bound = 73541407898602447685 := by decide +kernel
  rw [← cert]
  exact priced normal book population counts distinct

theorem bothSides {X : Type} (book : Line → Occurrences X)
    (one both overlap hull moment : Nat)
    (counts : ∀ r ∈ selective, matchesLine r (book r))
    (net : total selective (fun r => paid (book r)) + hull ≤ 10*one)
    (entries : 2*one ≤ both+overlap)
    (mixed : 5*11520*overlap ≤ 11520*hull+4*moment)
    (energy : moment ≤ 16179302115789256841980) :
    115614572462525685976 ≤ both := by
  have cert : total selective bound = 583690675547277477390 := by decide +kernel
  have h := priced selective book _ counts (Nat.le_refl _)
  rw [cert] at h
  omega

#print axioms transport
#print axioms free
#print axioms single
#print axioms bothSides
end Fto.Lower.PaletteBundle
