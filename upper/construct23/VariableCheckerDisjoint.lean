import VariableCheckerAnchor

/-! Two concrete variable anchors with disjoint checkerboard orbits.
    A monochromatic triple is preserved and reflected by checker moves. -/
namespace Fto.Construct23.VariableCheckerDisjoint
open Fto Fto.Algebra Fto.Construct23.VariableCheckerAnchor
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion

def site (i : Fin 3) : Site := Fin.ofNat 60 (36 + i.val)
def mono (s : State) : Prop := ∀ i, s (site i) = 36

private theorem site_closed : ∀ (m : Shift) (i : Fin 3),
    ∃ j : Fin 3, src (move m) (site i) = site j := by
  decide +kernel

private theorem site_back : ∀ (m : Shift) (i : Fin 3),
    ∃ j : Fin 3, src (move (undo m)) (site i) = site j := by
  decide +kernel

private theorem move_back : ∀ (m : Shift) (i : Site),
    src (move m) (src (move (undo m)) i) = i := by
  decide +kernel

private theorem mono_step (s : State) (m : Shift) :
    mono (step s (move m)) ↔ mono s := by
  constructor
  · intro h i
    obtain ⟨j,hj⟩ := site_back m i
    have hh := h j
    change s (src (move m) (site j)) = 36 at hh
    rw [← hj, move_back] at hh
    exact hh
  · intro h i
    obtain ⟨j,hj⟩ := site_closed m i
    change s (src (move m) (site i)) = 36
    rw [hj]
    exact h j

theorem mono_word (s : State) (w : List Shift) :
    mono (run s (w.map move)) ↔ mono s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change mono (run (step s (move m)) (w.map move)) ↔ _
    exact (ih _).trans (mono_step s m)

private theorem solved_goal : goal solved :=
  ⟨0, funext (by decide +kernel : ∀ i : Site, solved i =
    solved (Fin.ofNat 60 (readSite (frameRow 0) i)))⟩

private def base (b : Bool) : State := if b then step solved 3 else solved

private theorem base_legal (b : Bool) : legal (base b) := by
  cases b
  · exact ⟨[],rfl⟩
  · exact legal_run ⟨[],rfl⟩ [3]

private theorem base_cost (b : Bool) : within (base b) 1 := by
  cases b
  · exact ⟨[],by decide,solved_goal⟩
  · refine ⟨back [3],by decide,?_⟩
    change goal (run (run solved [3]) (back [3]))
    rw [ArrivalUnion.undo]
    exact solved_goal

private def anchor (b : Bool) : Anchor 1 := ⟨base b,base_legal b,base_cost b⟩

private theorem mono_base : mono (base false) := by
  intro i
  exact (by decide +kernel : ∀ j : Fin 3, solved (site j) = 36) i

private theorem not_mono_base : ¬ mono (base true) := by
  intro h
  exact (by decide +kernel : step solved 3 (site 1) ≠ 36) (h 1)

noncomputable def image (z : Bool × (Shell.Index × Edge)) : State :=
  point (anchor z.1) z.2.1 z.2.2

/-- The two full 933,120-state orbits are disjoint, each within twelve
    turns. No assertion is made about other anchor orbits. -/
theorem image_injective : Function.Injective image := by
  rintro ⟨b,⟨c,e⟩⟩ ⟨d,⟨f,h⟩⟩ he
  have iff_mono (a : Bool) (i : Shell.Index) (j : Edge) :
      mono (point (anchor a) i j) ↔ mono (base a) :=
    mono_word _ _
  have bd : b = d := by
    cases b <;> cases d
    · rfl
    · have hh : mono (point (anchor true) f h) := by
        change mono (image (true,(f,h)))
        rw [← he]
        exact (iff_mono false c e).mpr mono_base
      exact (not_mono_base ((iff_mono true f h).mp hh)).elim
    · have hh : mono (point (anchor true) c e) := by
        change mono (image (true,(c,e)))
        rw [he]
        exact (iff_mono false f h).mpr mono_base
      exact (not_mono_base ((iff_mono true c e).mp hh)).elim
    · rfl
  subst d
  have hh := point_injective (anchor b) (show
    point (anchor b) (c,e).1 (c,e).2 =
      point (anchor b) (f,h).1 (f,h).2 from he)
  exact congrArg (fun x => (b,x)) hh

theorem image_spec (z : Bool × (Shell.Index × Edge)) :
    legal (image z) ∧ within (image z) 12 :=
  ⟨point_legal _ _ _, point_cost _ _ _⟩

#print axioms mono_word
#print axioms image_injective
#print axioms image_spec
end Fto.Construct23.VariableCheckerDisjoint
