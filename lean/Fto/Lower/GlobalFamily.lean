import Fto.FamilyCertificate

/-! Check all 11,520 corner assignments in one packed batch. -/
namespace Fto.Lower.GlobalFamily
open Fto.Sliced Fto.Fibre

def rows (base : State) : Rows := fun p =>
  if p < 24 then cornerRows p else ones 11520 * base (Fin.ofNat 60 p)

theorem lane_eq (base : State) (bound : ∀ p, base p < 60) (i : Fin 11520) :
    lane (rows base) i.val = join base (corner i) := by
  funext p
  by_cases h : p.val < 24
  · simp only [lane,rows,h,↓reduceIte,join,corner]
  · simp only [lane,rows,h,↓reduceIte,join]
    have e : Fin.ofNat 60 p.val = p := Fin.ext (Nat.mod_eq_of_lt p.isLt)
    rw [e,byte_repeat i.isLt (Nat.lt_trans (bound p) (by decide : 60 < 256))]

theorem family (base : State) (bound : ∀ p, base p < 60)
    (goals : Nat) (moves : List Nat)
    (valid : good ⟨11520, rows base, goals, moves⟩ = true)
    (budget : moves.length ≤ 23)
    {s : State} (hs : legal s) (hb : sameBase s base) : within s 23 := by
  apply FamilyCertificate.family base bound _ hs hb
  intro i
  rw [← lane_eq base bound i]
  simp only [good,Bool.and_eq_true,decide_eq_true_eq] at valid
  exact weaken (replayBound ⟨11520, rows base, goals, moves⟩ valid.2 i) budget

#print axioms family
end Fto.Lower.GlobalFamily
