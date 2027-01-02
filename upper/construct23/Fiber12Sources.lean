import Fiber12Scope
import ProjectedTarget

/-! A small physical invariant excludes thirteen pinned sources from the
    entire named center fiber. -/
namespace Fto.Construct23.Fiber12Sources
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.Fiber12Scope Fto.Construct23.CenterFiberGeneral
open Fto.Construct23.ProjectedPalette Fto.Construct23.ProjectedTarget
open Fto.Construct23.BOrbitForest Fto.Construct23.WeakSliceFiber Fto.Construct23.SymmetryInverse
open Fto.Construct23.ProjectedHead (headWord selector)

set_option maxHeartbeats 20000000

private def links : List (Site × Site) :=
  [(36,42),(37,52),(38,41),(39,51),(40,43),(44,53)]

private def norm (i j : Site) : Site × Site :=
  if i.val ≤ j.val then (i,j) else (j,i)

private def cp (a b : Nat) : Nat × Nat := (min a b, max a b)
private def readLink (s : State) (p : Site × Site) := cp (s p.1) (s p.2)
private def sig (s : State) := links.map (readLink s)

private theorem read_norm (s : State) (i j : Site) :
    readLink s (norm i j) = cp (s i) (s j) := by
  unfold norm
  split
  · rfl
  · exact Prod.ext (Nat.min_comm _ _) (Nat.max_comm _ _)

private theorem links_closed (m : Shift) :
    (links.map fun p => norm (src (bmove m) p.1) (src (bmove m) p.2)).Perm
      (links.map fun p => norm p.1 p.2) := by
  have h : ∀ m : Shift,
      (links.map fun p => norm (src (bmove m) p.1) (src (bmove m) p.2)).Perm
        (links.map fun p => norm p.1 p.2) := by
    decide +kernel
  exact h m

private theorem sig_step (s : State) (m : Shift) :
    (sig (step s (bmove m))).Perm (sig s) := by
  have h' := (links_closed m).map (readLink s)
  simp only [List.map_map, Function.comp_def, read_norm] at h'
  change (links.map (fun p => cp (s (src (bmove m) p.1)) (s (src (bmove m) p.2)))).Perm
    (links.map (fun p => cp (s p.1) (s p.2)))
  exact h' 

private theorem sig_run (s : State) (w : List Shift) :
    (sig (run s (w.map bmove))).Perm (sig s) := by
  induction w generalizing s with
  | nil => exact List.Perm.refl _
  | cons m w ih => exact (ih (step s (bmove m))).trans (sig_step s m)

private theorem sig_reaches {s t : State} (h : Reaches s t) :
    (sig t).Perm (sig s) := by
  obtain ⟨w,hw,he⟩ := h
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← he, ← hu]
  exact sig_run _ _

private theorem decode_centers {s t : State} (h : centers s t) :
    centers (decode s) (decode t) := by
  have ok : ∀ i : Site, 36 ≤ i.val →
      36 ≤ (Symmetry.pos (inverseIndex selector) (pull headWord i)).val := by
    unfold selector headWord
    decide +kernel
  intro i hi
  unfold decode
  rw [read_pull, read_pull]
  exact congrArg (Symmetry.col (inverseIndex selector))
    (h _ (ok i hi))

private theorem sig_centers {s t : State} (h : centers s t) : sig s = sig t := by
  unfold sig
  apply List.map_congr_left
  intro p hp
  have hc : 36 ≤ p.1.val ∧ 36 ≤ p.2.val := by
    have hh : ∀ p ∈ links, 36 ≤ p.1.val ∧ 36 ≤ p.2.val := by decide +kernel
    exact hh p hp
  unfold readLink
  rw [h _ hc.1, h _ hc.2]

private def decodedLiteral : State := fun i =>
  ((0x2a2a2a2b2b2b262625272727282828292529292524242426181a1c23201b1e1d211f2219070104020401030000030506050301070400060206050702 : Nat) >>> (8*i.val)) % 256

private theorem decoded_eq : decode target = decodedLiteral := by
  funext i
  unfold decodedLiteral target decode
  revert i
  decide +kernel

private theorem separate : ∀ i : Fin 15, i ≠ 4 → i ≠ 12 →
    ¬ (sig (source i)).Perm (sig decodedLiteral) := by
  decide +kernel

/-- Any affordable hit from the pinned bank in this center fiber must
    originate at source 4 or 12. No assertion about other routes is needed. -/
theorem source_filter (s : State) (hs : centers s target) (i : Fin 15)
    (h : Reaches (source i) (decode s)) : i = 4 ∨ i = 12 := by
  by_cases h4 : i = 4
  · exact Or.inl h4
  by_cases h12 : i = 12
  · exact Or.inr h12
  have he := sig_centers (decode_centers hs)
  rw [decoded_eq] at he
  have hp := (sig_reaches h).symm
  rw [he] at hp
  exact False.elim (separate i h4 h12 hp)

/-- The restriction applies directly to the certified physical bank. -/
theorem bank_filter (i : Fin 15) (z : Shell.Index × Edge)
    (h : centers (pointAt i z) target) : i = 4 ∨ i = 12 := by
  apply source_filter (pointAt i z) h i
  change Reaches (source i) (decode (pointFrom (source i) z))
  rw [decode_point (source_legal i)]
  exact atKey_reaches _ _

#print axioms bank_filter
#print axioms source_filter
#print axioms sig_reaches
#print axioms decode_centers
