import PhysicalRunDecomposition

/-! Physical identities for fixed-middle double-coset normalization.
    A finite catalogue must still supply its own charged representatives. -/
namespace Fto.Construct23.ChargedTripleSlide
open Fto Fto.Construct23.ArrivalUnion
open Fto.Construct23.MultiRunRecognition Fto.Construct23.ShortRunGenerator
open Fto.Construct23.B03SegmentSupply
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

/-- Equality of labelled site actions is stronger than equality of colors
    at a particular state. -/
def labelled : State := fun i => i.val
def same (u v : List Move) : Prop := run labelled u = run labelled v

private theorem natural (f : Nat → Nat) (s : State) (w : List Move) :
    run (fun i => f (s i)) w = fun i => f (run s w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (fun i => f (step s m i)) w = _
    exact ih (step s m)

theorem same_run {u v : List Move} (h : same u v) (s : State) :
    run s u = run s v := by
  have h' := congrArg (fun t : State => fun i => s (Fin.ofNat 60 (t i))) h
  have he : (fun i : Site => s (Fin.ofNat 60 (labelled i))) = s := by
    funext i
    exact congrArg s (Fin.ext (by simp [labelled]))
  have hu := natural (fun n => s (Fin.ofNat 60 n)) labelled u
  have hv := natural (fun n => s (Fin.ofNat 60 n)) labelled v
  rw [he] at hu hv
  exact hu.trans (h'.trans hv.symm)

/-- Moving h across the middle b requires a physical representative j
    for b⁻¹ h⁻¹ b. The identity holds at every colored start. -/
theorem slide {h b j : List Move} (hj : same j (back b ++ back h ++ b))
    (s : State) : run s (h ++ b ++ j) = run s b := by
  simp only [run_append]
  rw [same_run hj,run_append,run_append,undo,undo]

/-- The converse identity, used to certify that a fixed-middle action
    collision is accounted for by a slide. -/
theorem slide_converse {h b j : List Move}
    (he : ∀ s, run s (h ++ b ++ j) = run s b) :
    same j (back b ++ back h ++ b) := by
  unfold same
  have hh := he (run (run labelled (back b)) (back h))
  simp only [run_append] at hh ⊢
  rw [undo_right,undo_right] at hh
  exact hh

/-- Every equality of labelled triples with the same middle action
    yields a slide. The outer factors are explicit physical words.
    The result does not assert that they are on a particular board. -/
theorem factor_collision {a b c a' c' : List Move}
    (he : same (a ++ b ++ c) (a' ++ b ++ c')) :
    same (back a ++ a' ++ b ++ c' ++ back c) b ∧
      same (c' ++ back c) (back b ++ back (back a ++ a') ++ b) := by
  have hh (s : State) : run s (back a ++ a' ++ b ++ c' ++ back c) = run s b := by
    have h := same_run he (run s (back a))
    simp only [run_append] at h ⊢
    rw [undo_right] at h
    rw [← h, undo]
  refine ⟨hh labelled,?_⟩
  apply slide_converse
  intro s
  simpa only [List.append_assoc] using hh s

private theorem side_back {d : Bool} (w : List Move)
    (hw : ∀ m ∈ w, onSide d m) : ∀ m ∈ back w, onSide d m := by
  have inv : ∀ (d : Bool) (m : Move), board m = d → board (inverse m) = d := by
    decide +kernel
  have eqv : ∀ (d : Bool) (m : Move), board m = d ↔ m ∈ alphabet d := by
    intro d m
    cases d <;> revert m <;> decide +kernel
  have hb (m : Move) (hm : onSide d m) : board m = d :=
    (eqv d m).2 ((mem_alphabet d m).2 hm)
  have hb' (m : Move) (hm : board m = d) : onSide d m :=
    (mem_alphabet d m).1 ((eqv d m).1 hm)
  induction w with
  | nil => simp [back]
  | cons m w ih =>
    intro x hx
    simp only [back, List.mem_append, List.mem_singleton] at hx
    rcases hx with hx | hx
    · exact ih (fun y hy => hw y (by simp [hy])) x hx
    · subst x
      exact hb' _ (inv _ _ (hb m (hw m (by simp))))

/-- Complete characterization of a fixed-middle labelled-action collision.
    Both slide factors remain on the outer board when the four outer
    words do. This supplies the algebraic justification for grouping
    fixed-middle triples by the conjugated intersection. -/
theorem fixed_middle {d : Bool} {a b c a' c' : List Move}
    (ha : ∀ m ∈ a, onSide d m) (hc : ∀ m ∈ c, onSide d m)
    (ha' : ∀ m ∈ a', onSide d m) (hc' : ∀ m ∈ c', onSide d m) :
    same (a ++ b ++ c) (a' ++ b ++ c') ↔
      ∃ h j : List Move, (∀ m ∈ h, onSide d m) ∧ (∀ m ∈ j, onSide d m) ∧
        same j (back b ++ back h ++ b) ∧ same a' (a ++ h) ∧
        same c' (j ++ c) := by
  constructor
  · intro he
    obtain ⟨_,hj⟩ := factor_collision he
    refine ⟨back a ++ a', c' ++ back c, ?_, ?_, hj, ?_, ?_⟩
    · intro m hm
      rcases List.mem_append.mp hm with hm | hm
      · exact side_back a ha m hm
      · exact ha' m hm
    · intro m hm
      rcases List.mem_append.mp hm with hm | hm
      · exact hc' m hm
      · exact side_back c hc m hm
    · unfold same
      simp only [run_append, undo]
    · unfold same
      simp only [run_append, undo_right]
  · rintro ⟨h,j,_,_,hj,hae,hce⟩
    unfold same
    simp only [run_append]
    rw [same_run hce, same_run hae]
    simp only [run_append]
    have hh := slide hj (run labelled a)
    simp only [run_append] at hh
    rw [hh]

/-- Replace both outer words by shorter representatives after the slide.
    Costs are actual word lengths, including the unchanged middle. -/
theorem replace {h b j a c a' c' : List Move}
    (hj : same j (back b ++ back h ++ b))
    (ha : same a' (a ++ h)) (hc : same c' (j ++ c))
    (cost : a'.length + c'.length ≤ a.length + c.length)
    (s : State) :
    run s (a' ++ b ++ c') = run s (a ++ b ++ c) ∧
      (a' ++ b ++ c').length ≤ (a ++ b ++ c).length := by
  constructor
  · simp only [run_append]
    rw [same_run hc, same_run ha]
    simp only [run_append]
    have hh := slide hj (run s a)
    simp only [run_append] at hh
    rw [hh]
  · simp only [List.length_append]
    omega

/-- A replacement can be used inside arbitrary charged surrounding words. -/
theorem in_context {h b j a c a' c' u v : List Move}
    (hj : same j (back b ++ back h ++ b))
    (ha : same a' (a ++ h)) (hc : same c' (j ++ c))
    (cost : a'.length + c'.length ≤ a.length + c.length) (s : State) :
    run s (u ++ (a' ++ b ++ c') ++ v) = run s (u ++ (a ++ b ++ c) ++ v) ∧
      (u ++ (a' ++ b ++ c') ++ v).length ≤ (u ++ (a ++ b ++ c) ++ v).length := by
  obtain ⟨he,hd⟩ := replace hj ha hc cost (run s u)
  constructor
  · simp only [run_append] at *
    rw [he]
  · simp only [List.length_append] at *
    omega

/-- A shortest solution cannot contain a more expensive representative of
    a fixed-middle labelled-action class. The surrounding word is unchanged. -/
theorem shortest_outer {s : State} {u a b c v a' c' : List Move}
    (hg : goal (run s (u ++ (a ++ b ++ c) ++ v)))
    (hmin : ∀ w, goal (run s w) → (u ++ (a ++ b ++ c) ++ v).length ≤ w.length)
    (he : same (a ++ b ++ c) (a' ++ b ++ c')) :
    a.length + c.length ≤ a'.length + c'.length := by
  have hr : run s (u ++ (a ++ b ++ c) ++ v) =
      run s (u ++ (a' ++ b ++ c') ++ v) := by
    simp only [run_append]
    have h := same_run he (run s u)
    simp only [run_append] at h
    rw [h]
  have hh := hmin (u ++ (a' ++ b ++ c') ++ v) (hr ▸ hg)
  simp only [List.length_append] at hh
  omega

/-- Equivalently, a shortest solution has no cheaper conjugate slide
    with certified outer representatives. -/
theorem shortest_no_slide {s : State} {u a b c v h j a' c' : List Move}
    (hg : goal (run s (u ++ (a ++ b ++ c) ++ v)))
    (hmin : ∀ w, goal (run s w) → (u ++ (a ++ b ++ c) ++ v).length ≤ w.length)
    (hj : same j (back b ++ back h ++ b))
    (ha : same a' (a ++ h)) (hc : same c' (j ++ c)) :
    a.length + c.length ≤ a'.length + c'.length := by
  have he : same (a ++ b ++ c) (a' ++ b ++ c') := by
    unfold same
    simp only [run_append]
    rw [same_run hc, same_run ha]
    simp only [run_append]
    have hh := slide hj (run labelled a)
    simp only [run_append] at hh
    exact congrArg (fun t => run t c) hh.symm
  exact shortest_outer hg hmin he

/-- A concrete cost-neutral fixed-middle swap, on all physical states. -/
theorem control (s : State) : run s [8,7,0] = run s [0,7,8] := by
  have hj : same [8] (back [7] ++ back [0] ++ [7]) := by
    unfold same labelled
    funext i
    revert i
    decide +kernel
  have ha : same [8] ([0] ++ [0]) := by
    unfold same labelled
    funext i
    revert i
    decide +kernel
  have hc : same [0] ([8] ++ [8]) := by
    unfold same labelled
    funext i
    revert i
    decide +kernel
  exact (replace (h := [0]) (b := [7]) (j := [8])
    (a := [0]) (c := [8]) (a' := [8]) (c' := [0])
    hj ha hc (by decide) s).1

#print axioms shortest_no_slide
#print axioms same_run
#print axioms fixed_middle
#print axioms factor_collision
#print axioms slide
#print axioms in_context
#print axioms control
end Fto.Construct23.ChargedTripleSlide
