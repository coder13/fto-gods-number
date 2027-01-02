import Fto.Symmetry
import Fto.Frames

/-! Legality and reverse cost transfer for the paired symmetry actions. -/
namespace Fto.Construct23.SymmetryLegalTransfer
open Fto

private def six (f : α → α) (x : α) := f (f (f (f (f (f x)))))

private theorem pos_six : ∀ k i, six (Orbit.pos k) i = i := by
  decide +kernel

private theorem col_six : ∀ (k : Orbit.Generator) (i : Site),
    six (Orbit.col k) i.val = i.val := by
  decide +kernel

private theorem act_six (k : Orbit.Generator) (s : State)
    (hs : ∀ i, s i < 60) : six (Orbit.act k) s = s := by
  funext i
  change six (Orbit.col k) (s (six (Orbit.pos k) i)) = s i
  rw [pos_six]
  exact col_six k ⟨s i,hs i⟩

theorem goal_legal {s : State} (h : goal s) : legal s := by
  obtain ⟨r,hr⟩ := h
  exact hr ▸ Fto.Physical.Frames.reachable r

theorem generator_legal (k : Orbit.Generator) {s : State} (hs : legal s) :
    legal (Orbit.act k s) := by
  obtain ⟨w,rfl⟩ := hs
  rw [Orbit.equiv]
  apply legal_run
  apply goal_legal
  have h : Orbit.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ i, Orbit.frame 0 i = solved i) i
  rw [← h]
  exact ⟨Orbit.rot k 0, funext (Orbit.correct k 0)⟩

/-- Each generator has exponent dividing six on bounded physical states.
    Five more applications reverse its effect without charging turns. -/
theorem generator_reverse (k : Orbit.Generator) {s : State}
    (hs : ∀ i, s i < 60) {n : Nat}
    (h : within (Orbit.act k s) n) : within s n := by
  have h2 := Orbit.preserves k h
  have h3 := Orbit.preserves k h2
  have h4 := Orbit.preserves k h3
  have h5 := Orbit.preserves k h4
  have h6 := Orbit.preserves k h5
  change within (six (Orbit.act k) s) n at h6
  rwa [act_six k s hs] at h6

private theorem from_transfer {s t : State} (hs : legal s)
    (h : Orbit.From (· = s) t) (n : Nat) :
    legal t ∧ (within t n → within s n) := by
  induction h with
  | start he => subst_vars; exact ⟨hs, id⟩
  | change k _ ih =>
    exact ⟨generator_legal k ih.1, fun ht =>
      ih.2 (generator_reverse k (Symmetry.legal_labels ih.1) ht)⟩

/-- Actual paired actions preserve legality and reflect costed solutions. -/
theorem paired_transfer {s : State} (hs : legal s) (a : Symmetry.Index) (n : Nat) :
    legal (Symmetry.act a s) ∧ (within (Symmetry.act a s) n → within s n) :=
  from_transfer hs (Symmetry.generated (Symmetry.legal_labels hs) a) n

#print axioms goal_legal
#print axioms generator_legal
#print axioms generator_reverse
#print axioms paired_transfer
end Fto.Construct23.SymmetryLegalTransfer
