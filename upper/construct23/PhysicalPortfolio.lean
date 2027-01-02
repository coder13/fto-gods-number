import MixedCornerBank

/-! Costed multi-exit transfer on actual physical states. A catalogue may
    omit entries. The exact residual is the intersection of the pulled-back
    missing masks, not a claim that those states have distance above budget. -/
namespace Fto.Construct23.PhysicalPortfolio
open Fto Fto.Algebra Fto.Construct23.ArrivalUnion
open Fto.Construct23.MixedCornerBank

set_option maxRecDepth 100000
set_option maxHeartbeats 0

structure Portfolio (X Y E : Type) where
  base : X → State
  legalBase : ∀ x, legal (base x)
  price : X → Nat
  solveBase : ∀ x, within (base x) (price x)
  bank : Y → List Move
  available : X → Y → Prop
  valid : X → E → Y → Prop
  exit : X → E → List Move
  next : X → E → X
  transport : X → E → Y → Y
  align : ∀ x e y, valid x e y →
    run (run (base x) (bank y)) (exit x e) =
      run (base (next x e)) (bank (transport x e y))

/-- Build a portfolio directly from physical paths from goal frames.
    Each base price is the length of its actual path. -/
def fromPaths {X Y E : Type} (frameId : X → Fin 12) (head : X → List Move)
    (bank : Y → List Move) (available : X → Y → Prop)
    (valid : X → E → Y → Prop) (exit : X → E → List Move)
    (next : X → E → X) (transport : X → E → Y → Y)
    (align : ∀ x e y, valid x e y →
      run (run (Fto.Construct23.ElevenBlocks.frame (frameId x)) (head x ++ bank y))
          (exit x e) =
        run (Fto.Construct23.ElevenBlocks.frame (frameId (next x e)))
          (head (next x e) ++ bank (transport x e y))) : Portfolio X Y E where
  base x := run (Fto.Construct23.ElevenBlocks.frame (frameId x)) (head x)
  legalBase x := legal_run
    (Fto.Construct23.SymmetryLegalTransfer.goal_legal
      (Fto.Construct23.ElevenBlocks.frame_goal (frameId x))) _
  price x := (head x).length
  solveBase x := ⟨back (head x), by simp only [back_length, Nat.le_refl], by
    rw [ArrivalUnion.undo]
    exact Fto.Construct23.ElevenBlocks.frame_goal _⟩
  bank := bank
  available := available
  valid := valid
  exit := exit
  next := next
  transport := transport
  align x e y h := by
    simpa only [run_append] using align x e y h

variable {X Y E : Type} (P : Portfolio X Y E)

def source (x : X) (y : Y) : State := run (P.base x) (P.bank y)
def priceAt (x : X) (y : Y) : Nat := P.price x + (P.bank y).length

def fitsExit (k : Nat) (x : X) (y : Y) (e : E) : Prop :=
  P.valid x e y ∧ P.available (P.next x e) (P.transport x e y) ∧
    (P.exit x e).length + priceAt P (P.next x e) (P.transport x e y) ≤ k

def residual (k : Nat) (x : X) (y : Y) : Prop :=
  ∀ e, ¬ fitsExit P k x y e

/-- Pull back a destination's affordable catalogue mask to the source
    index. The exit cost is charged before testing the destination. -/
def pulledMask (k : Nat) (x : X) (e : E) (y : Y) : Prop :=
  P.available (P.next x e) (P.transport x e y) ∧
    (P.exit x e).length + priceAt P (P.next x e) (P.transport x e y) ≤ k

theorem residual_masks (k : Nat) (x : X) (y : Y) :
    residual P k x y ↔ ∀ e, P.valid x e y → ¬ pulledMask P k x e y := by
  constructor
  · intro h e hv hm
    exact h e ⟨hv,hm⟩
  · intro h e he
    exact h e he.1 he.2

/-- Exact complement of the supplied costed portfolio, including invalid
    exits, unavailable entries and entries exceeding the total budget. -/
theorem exactResidual (k : Nat) (x : X) (y : Y) :
    residual P k x y ↔ ¬ ∃ e, fitsExit P k x y e := by
  simp only [residual, not_exists]

theorem source_legal (x : X) (y : Y) : legal (source P x y) :=
  legal_run (P.legalBase x) _

/-- A transported bank entry is paid for at its destination, with the
    actual exit charged in the source frame. -/
theorem exit_sound {k : Nat} {x : X} {y : Y} {e : E}
    (h : fitsExit P k x y e) : within (source P x y) k := by
  obtain ⟨hv,_,hc⟩ := h
  have hb : within (source P (P.next x e) (P.transport x e y))
      (priceAt P (P.next x e) (P.transport x e y)) := by
    unfold source priceAt
    have h := MixedCornerBank.covered (P.solveBase (P.next x e))
      (P.bank (P.transport x e y))
    exact weaken h (by omega)
  unfold source at hb ⊢
  rw [← P.align x e y hv] at hb
  exact prepend hb hc

/-- Direct certificates are needed only on the exact intersection of
    the pulled-back missing sets. No completeness of the bank is assumed. -/
theorem solve_with_residual (k : Nat)
    (direct : ∀ x y, residual P k x y → within (source P x y) k) :
    ∀ x y, legal (source P x y) ∧ within (source P x y) k := by
  classical
  intro x y
  refine ⟨source_legal P x y, ?_⟩
  by_cases h : residual P k x y
  · exact direct x y h
  · rw [exactResidual] at h
    obtain ⟨e,he⟩ := Classical.byContradiction h
    exact exit_sound P he

/-- A portfolio proves a global bound only with an additional physical
    representation theorem for every legal state and direct repairs for
    every surviving index. -/
theorem upper_of_representation (k : Nat)
    (represent : ∀ s, legal s → ∃ x y, source P x y = s)
    (direct : ∀ x y, residual P k x y → within (source P x y) k) :
    upper k := by
  intro s hs
  obtain ⟨x,y,h⟩ := represent s hs
  rw [← h]
  exact (solve_with_residual P k direct x y).2

/-- For two selected exits, an overestimate of each missing mask suffices
    for a direct repair on their intersection. The physical frame is fixed
    by align; no freeness of the corner action is required. -/
theorem two_exits (k : Nat) (x : X) (a b : E) (y : Y)
    (direct : ¬ fitsExit P k x y a → ¬ fitsExit P k x y b →
      within (source P x y) k) : within (source P x y) k := by
  classical
  by_cases ha : fitsExit P k x y a
  · exact exit_sound P ha
  · by_cases hb : fitsExit P k x y b
    · exact exit_sound P hb
    · exact direct ha hb

/-- A bridge can end in a paired symmetry image of a bank entry.
    The symmetry is free in the metric, while the exit and bank words
    are charged. Legality of the source is essential for reflection. -/
theorem symmetry_bank_sound {s b : State} (hs : legal s)
    (exit bank : List Move) (a : Symmetry.Index) {d k : Nat}
    (hb : within b d)
    (align : Symmetry.act a (run s exit) = run b bank)
    (cost : exit.length + (d + bank.length) ≤ k) : within s k := by
  have h := MixedCornerBank.covered hb bank
  rw [← align] at h
  have ht := (Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs exit) a _).2 h
  exact prepend ht (by omega)

/-- A labelled conjugacy check on the words suffices for alignment on
    every physical state, including states with repeated colors. The
    destination base is the source base after the exit. -/
theorem align_from_conjugacy (s : State) (bankWord exitWord newWord : List Move)
    (conjugate : ∀ i : Site,
      pull bankWord (pull exitWord i) = pull exitWord (pull newWord i)) :
    run (run s bankWord) exitWord = run (run s exitWord) newWord := by
  funext i
  rw [MixedCornerBank.read_pull, MixedCornerBank.read_pull,
      MixedCornerBank.read_pull, MixedCornerBank.read_pull, conjugate]

/-- Sitewise checks suffice for the physical alignment premise. -/
theorem align_of_reads (x : X) (e : E) (y : Y)
    (h : ∀ i : Site, run (P.base x) (P.bank y) (pull (P.exit x e) i) =
      run (P.base (P.next x e)) (P.bank (P.transport x e y)) i) :
    run (run (P.base x) (P.bank y)) (P.exit x e) =
      run (P.base (P.next x e)) (P.bank (P.transport x e y)) := by
  funext i
  rw [MixedCornerBank.read_pull]
  exact h i

#print axioms align_from_conjugacy
#print axioms symmetry_bank_sound
#print axioms residual_masks
#print axioms upper_of_representation
#print axioms exit_sound
#print axioms solve_with_residual
#print axioms two_exits
end Fto.Construct23.PhysicalPortfolio
