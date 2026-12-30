import Fto.Extended
import Fto.Remaining
import Fto.Symmetry
import Fto.Slots

namespace Fto.Certified
open Sliced

/-- Rows of the two disjoint input files. Distinctness is an external check. -/
def row (s : State) : Prop := Extended.representative s ∨ Remaining.representative s

theorem size : (Extended.batches.map Batch.count).sum +
    (Remaining.batches.map Batch.count).sum = 157254 := by
  rw [Extended.laneCount, Remaining.laneCount]

theorem direct (s : State) (h : row s) : within s 32 :=
  h.elim (Extended.certificates s) (Remaining.certificates s)

private theorem labels {s : State} {n : Nat} (h : within s n) : ∀ i, s i < 60 := by
  obtain ⟨w,hlen,hg⟩ := h
  clear hlen n
  induction w generalizing s with
  | nil =>
    change goal s at hg
    obtain ⟨r, rfl⟩ := hg
    have hsol : ∀ i, solved i < 60 := by decide +kernel
    exact fun _ => hsol _
  | cons m w ih =>
    intro i
    have ht := ih (s := step s m) hg (src (inverse m) i)
    change step (step s m) (inverse m) i < 60 at ht
    rwa [undo_step] at ht

/-- The finite action covers every image, including those outside a chosen frame. -/
def covered (t : State) : Prop :=
  ∃ s, row s ∧ ∃ a : Symmetry.Index, Symmetry.act a s = t

theorem images {s : State} (h : row s) (a : Symmetry.Index) :
    within (Symmetry.act a s) 32 :=
  Symmetry.expand (labels (direct _ h)) (direct _ h) a

theorem solved32 {t : State} (h : covered t) : within t 32 := by
  obtain ⟨s,hs,a,rfl⟩ := h
  exact images hs a

/-- The physical slot table and the 22-turn finish remain external premises.
    No solver or GPU correctness hypothesis is needed for the direct words. -/
theorem tenLabels {a : Atlas} (r : Slots.Map a) (hd : a.descent)
    (filter : ∀ s, legal s → ¬ Slots.entrance r Direct.ten s → covered s)
    (base : ∀ j, Slots.covers (r.target j) 23)
    (finish : ∀ j, Direct.ten j → Slots.covers (r.target j) 22) : upper 32 :=
  Slots.reduce32 r hd Direct.ten (P := covered) (fun _ => solved32)
    (fun s hs h => .start (filter s hs h)) base finish
end Fto.Certified
