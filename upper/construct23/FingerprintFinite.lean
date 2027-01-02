import Fto.HA

/-! A finite certificate for the five-probe key. -/
namespace Fto.Construct23.FingerprintFinite
open Fto Fto.Algebra

def probes : Fin 5 → Fin 3 × Tip :=
  fun j => ([(1,6),(1,9),(0,4),(0,1),(1,11)] : List (Fin 3 × Tip)).getD j.val (0,0)

def key (f : Tip → Tip) (j : Fin 5) : Nat :=
  (tipSite (probes j).1 (f (probes j).2)).val / 2

def code (f : Tip → Tip) : Nat :=
  key f 0 + 16 * (key f 1 + 16 * (key f 2 + 16 * (key f 3 + 16 * key f 4)))

theorem key_bound (f : Tip → Tip) (j : Fin 5) : key f j < 16 := by
  have h : ∀ (r : Fin 5) (t : Tip), (tipSite (probes r).1 t).val < 32 := by decide +kernel
  unfold key
  have := h j (f (probes j).2)
  omega

theorem code_inj {f g : Tip → Tip} (h : code f = code g) : key f = key g := by
  have a := key_bound f 0
  have b := key_bound f 1
  have c := key_bound f 2
  have d := key_bound f 3
  have e := key_bound g 0
  have k := key_bound g 1
  have l := key_bound g 2
  have m := key_bound g 3
  unfold code at h
  have h0 : key f 0 = key g 0 := by omega
  have h1 : key f 1 = key g 1 := by omega
  have h2 : key f 2 = key g 2 := by omega
  have h3 : key f 3 = key g 3 := by omega
  have h4 : key f 4 = key g 4 := by omega
  funext j
  have hj : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 ∨ j = 4 := by omega
  rcases hj with rfl | rfl | rfl | rfl | rfl <;> assumption

#print axioms code_inj
end Fto.Construct23.FingerprintFinite
