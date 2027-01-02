import Fto.Model

/-! A bank's site actions can be checked once and reused for any states.
    Each use must still establish the full physical goal equality. -/
namespace Fto.NeighborBank
open Fto

def action : List Move → Site → Site
  | [], p => p
  | m :: w, p => src m (action w p)

theorem run_action (w : List Move) (s : State) (p : Site) :
    run s w p = s (action w p) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w p = _
    rw [ih]
    rfl

/-- A verified bank can serve any collection of full-state endpoints.
    The caller supplies a goal frame and a physical equality for each hit. -/
theorem covered {N : Nat} (words : Fin N → List Move)
    (perm : Fin N → Site → Site)
    (verified : ∀ i p, perm i p = action (words i) p)
    (cost : ∀ i, (words i).length ≤ 23)
    (i : Fin N) (r : Fin 12) (s : State)
    (hit : ∀ p, s (perm i p) = solved (Fin.ofNat 60 (readSite (frameRow r.val) p))) :
    within s 23 := by
  refine ⟨words i, cost i, r, ?_⟩
  funext p
  rw [run_action, ← verified i p]
  exact hit p

-- Small concrete control. The same checked permutation is used for any
-- physical state satisfying the corresponding endpoint equality.
def words (i : Fin 2) : List Move := if i.val = 0 then [0,1] else [9,8]
def perm (i : Fin 2) (p : Site) : Site :=
  Fin.ofNat 60 (readSite (if i.val = 0 then 0x3b2d373830323534333a392f31362e2c2b2a28272925242619221c20211e1d1f231a1b180a09080b1312111002010003060504070e0d0c0f17161514 else 0x3b323138392e353433362f37302d3a2c2b2a2729282426251b221f201c1e1d21191a231803020100131211100407060514171615080b0a090c0f0e0d) p)
theorem bank_ok : ∀ i p, perm i p = action (words i) p := by decide +kernel
theorem bank_cost : ∀ i, (words i).length ≤ 23 := by decide
theorem control (i : Fin 2) (r : Fin 12) (s : State)
    (hit : ∀ p, s (perm i p) = solved (Fin.ofNat 60 (readSite (frameRow r.val) p))) :
    within s 23 := covered words perm bank_ok bank_cost i r s hit
#print axioms control
end Fto.NeighborBank
