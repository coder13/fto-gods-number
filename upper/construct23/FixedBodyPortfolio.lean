import FixedBodyCriterion
import PhysicalPortfolio

/-! Multi-exit transfer on the exact physical fixed-body corner inventory.
    Destination masks may be incomplete. Symmetry is charged zero turns. -/
namespace Fto.Construct23.FixedBodyPortfolio
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

structure Panel (X E : Type) where
  body : X → State
  known : X → Nat → Fin 11520 → Prop
  sound : ∀ x d i, legal (join (body x) (corner i)) →
    known x d i → within (join (body x) (corner i)) d
  valid : X → E → Fin 11520 → Prop
  exit : X → E → List Move
  next : X → E → X
  rank : X → E → Fin 11520 → Fin 11520
  symmetry : X → E → Fin 11520 → Symmetry.Index
  aligned : ∀ x e i, valid x e i →
    Symmetry.act (symmetry x e i) (run (join (body x) (corner i)) (exit x e)) =
      join (body (next x e)) (corner (rank x e i))

/-- Link an existing physical mask and sparse packed receipts to the
    variable-budget destination interface. The original mask and batches
    have a proved price n. More budget preserves those certificates. -/
def rankKnown {X : Type} (body : X → State) (n : Nat)
    (mask : X → Nat) (bs : (x : X) → List (RankBatch (body x) n))
    (x : X) (d : Nat) (i : Fin 11520) : Prop :=
  n ≤ d ∧ ((mask x).testBit i.val = true ∨ rankHit (bs x) i)

theorem rankKnown_sound {X : Type} (body : X → State) (n : Nat)
    (mask : X → Nat) (bs : (x : X) → List (RankBatch (body x) n))
    (prior : ∀ x i, (mask x).testBit i.val = true →
      legal (join (body x) (corner i)) → within (join (body x) (corner i)) n)
    (x : X) (d : Nat) (i : Fin 11520)
    (hl : legal (join (body x) (corner i)))
    (h : rankKnown body n mask bs x d i) : within (join (body x) (corner i)) d := by
  obtain ⟨hd,hm | hb⟩ := h
  · exact weaken (prior x i hm hl) hd
  · exact weaken (rankCovered hb) hd

variable {X E : Type} (P : Panel X E)

def hit (k : Nat) (x : X) (i : Fin 11520) (e : E) : Prop :=
  P.valid x e i ∧ (P.exit x e).length ≤ k ∧
    P.known (P.next x e) (k - (P.exit x e).length) (P.rank x e i)

def missing (k : Nat) (x : X) (i : Fin 11520) : Prop := ∀ e, ¬ hit P k x i e

theorem exact_missing (k : Nat) (x : X) (i : Fin 11520) :
    missing P k x i ↔ ¬ ∃ e, hit P k x i e := by
  simp only [missing, not_exists]

/-- The legal target at the actual transported rank is derived from
    the physical alignment and the legality of the source. -/
theorem hit_sound {k : Nat} {x : X} {i : Fin 11520} {e : E}
    (hs : legal (join (P.body x) (corner i))) (h : hit P k x i e) :
    within (join (P.body x) (corner i)) k := by
  obtain ⟨hv,hl,hk⟩ := h
  have hl' := legal_run hs (P.exit x e)
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    hl' (P.symmetry x e i) (k - (P.exit x e).length)
  have he := P.aligned x e i hv
  have hd : within (join (P.body (P.next x e)) (corner (P.rank x e i)))
      (k - (P.exit x e).length) := by
    apply P.sound _ _ _
    · rw [← he]
      exact ht.1
    · exact hk
  rw [← he] at hd
  exact prepend (ht.2 hd) (by omega)

/-- All remaining obligations are precisely the legal indexed joins
    outside every affordable transported destination mask. -/
theorem panel_criterion (k : Nat) :
    (∀ x i, legal (join (P.body x) (corner i)) →
      missing P k x i → within (join (P.body x) (corner i)) k) ↔
    ∀ x s, legal s → sameBase s (P.body x) → within s k := by
  classical
  constructor
  · intro rest x
    apply (exactCriterion (P.body x) k).mp
    intro i hi
    by_cases h : missing P k x i
    · exact rest x i hi h
    · obtain ⟨e,he⟩ := Classical.byContradiction
        (show ¬¬ ∃ e, hit P k x i e from fun hn => h ((exact_missing P k x i).mpr hn))
      exact hit_sound P hi he
  · intro all x i hi _
    apply all x _ hi
    intro j hj
    unfold join
    have hn : ¬ j.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- A complete global cover still requires representation by the
    selected physical bodies or an independently certified remainder. -/
theorem upper_of_panel (k : Nat)
    (represent : ∀ s, legal s → ∃ x, sameBase s (P.body x))
    (rest : ∀ x i, legal (join (P.body x) (corner i)) →
      missing P k x i → within (join (P.body x) (corner i)) k) :
    upper k := by
  have h := (panel_criterion P k).mp rest
  intro s hs
  obtain ⟨x,hx⟩ := represent s hs
  exact h x s hs hx

#print axioms rankKnown_sound
#print axioms hit_sound
#print axioms panel_criterion
#print axioms upper_of_panel
end Fto.Construct23.FixedBodyPortfolio
