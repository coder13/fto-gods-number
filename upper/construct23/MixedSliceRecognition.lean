import MixedSliceTranslations

/-! Recognition of the charged translated family from a physical state.
The edge reading identifies at most one continuation. After undoing it,
the existing literal B-family recognizer decides the remaining membership. -/
namespace Fto.Construct23.MixedSliceRecognition
open Fto Fto.Fibre Fto.Algebra Fto.Lower Fto.Lower.LegalCoordinates
open Fto.Construct23.MixedSliceTranslations Fto.Construct23.NativeSliceBody
open Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.CheckerSideSwap Fto.Construct23.ArrivalUnion

theorem image_iff (s : State) :
    (∃ z : Fin 81 × Shell.Index, point z = s) ↔
      ∃ a : Fin 81, edgeRead s = reference a ∧ fits (run s (back (suffix a))) := by
  constructor
  · rintro ⟨⟨a,c⟩,h⟩
    refine ⟨a, ?_, ?_⟩
    · rw [← h]
      exact edge_point a c
    · rw [← h]
      change fits (run (run (state (middle c)) (suffix a)) (back (suffix a)))
      rw [ArrivalUnion.undo]
      exact ⟨c,fun _ _ => rfl,fun _ _ => rfl⟩
  · rintro ⟨a,_,hf⟩
    obtain ⟨c,hc⟩ := (fit_exact _).1 hf
    refine ⟨(a,c), ?_⟩
    change run (state (middle c)) (suffix a) = s
    rw [← hc, ArrivalUnion.undo_right]

theorem owner_unique {s : State} {a b : Fin 81}
    (ha : edgeRead s = reference a) (hb : edgeRead s = reference b) : a = b :=
  reference_injective (ha.symm.trans hb)

/-- The recognized continuation and core index are both unique. -/
theorem witness_unique {s : State} {x y : Fin 81 × Shell.Index}
    (hx : point x = s) (hy : point y = s) : x = y :=
  point_injective (hx.trans hy.symm)

theorem recognized_bound (s : State)
    (h : ∃ a : Fin 81, edgeRead s = reference a ∧ fits (run s (back (suffix a)))) :
    legal s ∧ inSlice s ∧ within s 23 := by
  obtain ⟨z,hz⟩ := (image_iff s).2 h
  rw [← hz]
  exact point_bound z


/-- Exact membership using the literal edge and center readings and the
    unique corner projection of the inverse-translated state. -/
theorem projected_iff (s : State) :
    (∃ z : Fin 81 × Shell.Index, point z = s) ↔
      ∃ a : Fin 81, edgeRead s = reference a ∧
        ∃ c : Shell.Index,
          sameCorners (run s (back (suffix a))) (state (middle c)) ∧
          offTips (run s (back (suffix a))) ∧ onTips (run s (back (suffix a))) c := by
  rw [image_iff]
  constructor
  · rintro ⟨a,he,hf⟩
    obtain ⟨c,hc⟩ := (fit_exact _).1 hf
    refine ⟨a,he,c,?_,?_,?_⟩
    · rw [hc]
      exact fun _ _ => rfl
    · rw [hc]
      exact core_off c
    · rw [hc]
      exact core_on c
  · rintro ⟨a,he,c,hc,ho,ht⟩
    obtain ⟨d,hd⟩ := (reduced_iff _).1 ⟨c,hc,ho,ht⟩
    exact ⟨a,he,(fit_exact _).2 ⟨d,hd⟩⟩

/-- An exact projection test can be charged through an arbitrary access
    word and paired frame. Failure says nothing about shorter solutions
    outside this particular family. -/
theorem projected_access {s : State} (hs : legal s) (w : List Move)
    (g : Symmetry.Index) (a : Fin 81)
    (he : edgeRead (Symmetry.act g (run s w)) = reference a)
    (hf : ∃ c : Shell.Index,
      sameCorners (run (Symmetry.act g (run s w)) (back (suffix a))) (state (middle c)) ∧
      offTips (run (Symmetry.act g (run s w)) (back (suffix a))) ∧
      onTips (run (Symmetry.act g (run s w)) (back (suffix a))) c)
    (hc : (suffix a).length + w.length ≤ 7) : within s 23 := by
  obtain ⟨z,hz⟩ := (projected_iff _).2 ⟨a,he,hf⟩
  have ha : z.1 = a := reference_injective
    ((edge_point z.1 z.2).symm.trans ((congrArg edgeRead hz).trans he))
  -- The owner is determined by the edge reading, independent of corners.
  apply access_23 hs w g z
  · rw [ha]
    exact hc
  · exact hz.symm

#print axioms image_iff
#print axioms owner_unique
#print axioms witness_unique
#print axioms recognized_bound
#print axioms projected_iff
#print axioms projected_access
end Fto.Construct23.MixedSliceRecognition
