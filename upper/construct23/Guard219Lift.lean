import CenterFiberGeneral
import Family215
import Fto.Symmetry

/-! Costed lifting of a two-turn center guard and exceptional fibers.
    The native guard-access and eight-orbit census remain explicit premises. -/
namespace Fto.Construct23.Guard219Lift
open Fto Fto.Construct23.CenterFiberGeneral Fto.Construct23.Family215
open Fto.Lower.LegalCoordinates

/-- Exceptional fibers can be checked by the fixed-center catalogue. -/
theorem fiber_from_catalogue (t : Position)
    (h : ∀ i : CenterFixedFiber.Index,
      within ((Classical.choose (exact_fiber t)) i).val.val 23) :
    ∀ s, legal s → centers s t.val → within s 23 :=
  (coverage_iff t 23).mpr h

/-- A guard hit costs two turns, so its certificate must cost at most 21.
    Exceptional states are priced directly at 23, with no extra prefix. -/
theorem upper_of_guard (guard : State → Prop) (reps : List Position)
    (guard_solved : ∀ s, legal s → guard s → within s 21)
    (rep_solved : ∀ t ∈ reps, ∀ s, legal s → centers s t.val → within s 23)
    (access : ∀ s, legal s →
      (∃ w : List Move, w.length ≤ 2 ∧ guard (run s w)) ∨
      (∃ t ∈ reps, ∃ a : Symmetry.Index, ∃ u, legal u ∧
        centers u t.val ∧ Symmetry.act a u = s)) :
    upper 23 := by
  intro s hs
  rcases access s hs with ⟨w,hw,hg⟩ | ⟨t,ht,a,u,hu,hc,he⟩
  · exact prepend (guard_solved _ (legal_run hs w) hg) (by omega)
  · rw [← he]
    exact Symmetry.expand (bounded_legal hu) (rep_solved t ht u hu hc) a

/-- Center equality is preserved by every physical move, even when
    stickers of a color are repeated. -/
theorem centers_run {s t : State} (h : centers s t) (w : List Move) :
    centers (run s w) (run t w) := by
  have closed : ∀ m i, 36 ≤ (i : Site).val → 36 ≤ (src m i).val := by
    decide +kernel
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    exact ih (fun i hi => h _ (closed m i hi))

/-- A witnessed guard entry on one legal center representative is valid
    throughout its fiber. This charges the same word in the same frame. -/
theorem guard_access_transfer (guard : State → Prop)
    (guard_centers : ∀ s t, centers s t → guard s → guard t)
    {s t : State} (h : centers s t)
    (entry : ∃ w : List Move, w.length ≤ 2 ∧ guard (run s w)) :
    ∃ w : List Move, w.length ≤ 2 ∧ guard (run t w) := by
  obtain ⟨w,hw,hg⟩ := entry
  exact ⟨w,hw,guard_centers _ _ (centers_run h w) hg⟩

/-- It suffices to check guard accessibility on one legal representative
    per named center pair. The exceptional case retains its own 23 charge. -/
theorem access_from_representatives (guard exceptional : State → Prop)
    (guard_centers : ∀ s t, centers s t → guard s → guard t)
    (exceptional_centers : ∀ s t, centers s t → exceptional s → exceptional t)
    (reps : List Position)
    (classified : ∀ t : Position, ∃ s ∈ reps, centers s.val t.val)
    (checked : ∀ s ∈ reps,
      (∃ w : List Move, w.length ≤ 2 ∧ guard (run s.val w)) ∨ exceptional s.val) :
    ∀ t, legal t →
      (∃ w : List Move, w.length ≤ 2 ∧ guard (run t w)) ∨ exceptional t := by
  intro t ht
  obtain ⟨s,hs,hc⟩ := classified ⟨t,ht⟩
  rcases checked s hs with h|h
  · exact Or.inl (guard_access_transfer guard guard_centers hc h)
  · exact Or.inr (exceptional_centers _ _ hc h)

#print axioms centers_run
#print axioms guard_access_transfer
#print axioms access_from_representatives
#print axioms fiber_from_catalogue
#print axioms upper_of_guard
end Fto.Construct23.Guard219Lift
