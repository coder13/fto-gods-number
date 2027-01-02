import PricedTailMeet

/-! Coordinate tests for a target-owned final A action. -/
namespace Fto.Construct23.PhysicalTailMatcher
open Fto Fto.Algebra Fto.Construct23.AlternatingRecognition
open Fto.Construct23.FullBPhysical Fto.Construct23.BOrbitForest
open Fto.Construct23.VariableCheckerScores8

/-- The labelled tips and all ring sites give a complete physical test.
    Repeated colours do not permit replacing either conjunction by a
    comparison of multisets. -/
theorem match_iff (s t : State) (c : Shell.Index) (e : Edge) :
    atA s (c,e) = t ↔
      (∀ r i, s (tipSite r (Shell.perm c i)) = t (tipSite r i)) ∧
      (∀ r f i, s (ringSite r f (i + offset e f)) = t (ringSite r f i)) := by
  have ht (r : Fin 3) (i : Tip) :
      atA s (c,e) (tipSite r i) = s (tipSite r (Shell.perm c i)) := by
    unfold atA
    rw [tips, (wordAt_spec c e).2.1]
  have hr (r : Fin 2) (f : Fin 4) (i : Fin 3) :
      atA s (c,e) (ringSite r f i) = s (ringSite r f (i + offset e f)) := by
    unfold atA
    rw [rings, (wordAt_spec c e).2.2]
  constructor
  · intro h
    exact ⟨fun r i => (ht r i).symm.trans (congrFun h _),
      fun r f i => (hr r f i).symm.trans (congrFun h _)⟩
  · rintro ⟨h,g⟩
    funext j
    rcases partition j with ⟨r,i,rfl⟩ | ⟨r,f,i,rfl⟩
    · exact (ht r i).trans (h r i)
    · exact (hr r f i).trans (g r f i)

/-- A score mismatch rejects every A-only continuation, regardless of
    its length. Matching scores still require the full site test. -/
theorem mismatch {s t : State} (h : code s ≠ code t) :
    ¬ ∃ w : List Shift, run s (w.map move) = t := by
  rintro ⟨w,hw⟩
  apply h
  exact (code_word s w).symm.trans (congrArg code hw)

/-- A positive radius bit plus the physical site test yields a
    replayable, charged final A word. No negative-bit claim is made. -/
theorem priced_hit {s t : State} (d : Nat) (hd : d < 12)
    (c : Shell.Index) (e : Edge)
    (hit : (Shell.reach c).testBit (Shell.addr d e) = true)
    (tips_ok : ∀ r i, s (tipSite r (Shell.perm c i)) = t (tipSite r i))
    (rings_ok : ∀ r f i, s (ringSite r f (i + offset e f)) = t (ringSite r f i)) :
    ∃ w : List Shift, w.length ≤ d ∧ run s (w.map move) = t := by
  have he := (match_iff s t c e).2 ⟨tips_ok,rings_ok⟩
  have hz := shortKey_hit d hd (c,e) hit
  obtain ⟨w,hw,hc,he'⟩ := hz
  refine ⟨w,hw,?_⟩
  unfold atA at he
  rw [← he]
  exact Algebra.sameRun (hc.trans (wordAt_spec c e).2.1.symm)
    (he'.trans (wordAt_spec c e).2.2.symm) s

#print axioms match_iff
#print axioms mismatch
#print axioms priced_hit
end Fto.Construct23.PhysicalTailMatcher
