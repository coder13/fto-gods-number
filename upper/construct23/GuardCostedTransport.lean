import GuardMultiSliceCorners

/-! Costed physical transport for arbitrary entrances and body-fixed tails. -/
namespace Fto.Construct23.GuardCostedTransport
open Fto Fto.Construct23.TraceCapacity Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.Guard221Symmetry Fto.Construct23.GuardFamilySymmetry

/-- A tail fixing the labelled non-corner sites preserves the selected
    side of an entrance. This is a physical equality, including repeated
    center colors. -/
theorem slice_append (p : Slice) (u v : List Move)
    (hu : sliceMatch p (run solved u))
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i) :
    sliceMatch p (run solved (u ++ v)) := by
  rw [run_append]
  intro i
  rw [read_pull]
  have hi : 24 ≤ (Fto.Construct23.GuardSideCodec.slot p.side i).val :=
    (by decide +kernel : ∀ b j, 24 ≤ (Fto.Construct23.GuardSideCodec.slot b j).val) _ _
  rw [hv _ hi]
  exact hu i

/-- An entrance and a body-fixed tail give a charged solution and preserve
    the entrance's selected slice. No completeness of the tail bank is
    assumed. -/
theorem certificate (p : Slice) (u v : List Move) (k : Nat)
    (hu : sliceMatch p (run solved u))
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i)
    (cost : u.length + v.length ≤ k) :
    legal (run solved (u ++ v)) ∧
      sliceMatch p (run solved (u ++ v)) ∧
      within (run solved (u ++ v)) k := by
  refine ⟨⟨_,rfl⟩, slice_append p u v hu hv, back (u ++ v), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [run_back]
    exact Fto.Construct23.GuardSelectedCornerFamily.goal_solved

/-- Paired actions transport the charged solution to every physical image.
    The named slice itself need not be fixed by the action. -/
theorem transported (p : Slice) (u v : List Move) (k : Nat)
    (hu : sliceMatch p (run solved u))
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i)
    (cost : u.length + v.length ≤ k) (a : Symmetry.Index) :
    legal (Symmetry.act a (run solved (u ++ v))) ∧
      within (Symmetry.act a (run solved (u ++ v))) k := by
  obtain ⟨hl,_,hs⟩ := certificate p u v k hu hv cost
  have h := within_act hl a k
  exact ⟨h.1,h.2 hs⟩

/-- Match a target to the body of a short entrance and to the corners
    after a particular body-fixed tail. No distinct-color assumption is
    required. The tail's action is evaluated at the actual entrance. -/
def fits (s : State) (u v : List Move) : Prop :=
  (∀ i : Site, 24 ≤ i.val → s i = run solved u i) ∧
  (∀ i : Site, i.val < 24 → s i = run solved u (pull v i))

theorem fits_eq (s : State) (u v : List Move)
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i)
    (hf : fits s u v) : s = run solved (u ++ v) := by
  funext i
  rw [run_append, read_pull]
  by_cases hi : 24 ≤ i.val
  · rw [hv i hi]
    exact hf.1 i hi
  · exact hf.2 i (by omega)

theorem generated_fits (u v : List Move)
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i) :
    fits (run solved (u ++ v)) u v := by
  constructor
  · intro i hi
    rw [run_append, read_pull, hv i hi]
  · intro i _
    rw [run_append, read_pull]

/-- The existing multi-slice bank is an instance of the physical fit test.
    Future banks can use the same theorem with different words and costs. -/
theorem multi_slice_fit (e : List Move × Slice)
    (w : List Move) (hw : w ∈ GuardExpandedCornerFamily.words) :
    fits (GuardMultiSliceCorners.state e w) e.1 w :=
  generated_fits _ _ (GuardExpandedCornerFamily.words_ok w hw).2

theorem solve_fits (s : State) (u v : List Move) (k : Nat)
    (hv : ∀ i : Site, 24 ≤ i.val → pull v i = i)
    (hf : fits s u v) (cost : u.length + v.length ≤ k) :
    legal s ∧ within s k := by
  rw [fits_eq s u v hv hf]
  refine ⟨⟨_,rfl⟩,back (u ++ v), ?_, ?_⟩
  · simpa only [back_length, List.length_append] using cost
  · rw [run_back]
    exact Fto.Construct23.GuardSelectedCornerFamily.goal_solved

/-- A costed family can certify a whole selected slice by furnishing a
    matching entrance and tail for every legal target in that slice. -/
theorem slice_of_fits (p : Slice) (k : Nat)
    (supply : ∀ s, legal s → sliceMatch p s →
      ∃ u v : List Move, (∀ i : Site, 24 ≤ i.val → pull v i = i) ∧
        fits s u v ∧ u.length + v.length ≤ k) :
    ∀ s, legal s → sliceMatch p s → within s k := by
  intro s hs hp
  obtain ⟨u,v,hv,hf,hc⟩ := supply s hs hp
  exact (solve_fits s u v k hv hf hc).2

/-- The remaining global obligation is a charged physical cover.
    At most two turns of access leave at most 21 for a fitted certificate.
    Symmetry transports the complete target before the fit is tested. -/
theorem upper_of_fits
    (supply : ∀ s, legal s → ∃ w : List Move, w.length ≤ 2 ∧
      ∃ a : Symmetry.Index, ∃ u v : List Move,
        (∀ i : Site, 24 ≤ i.val → pull v i = i) ∧
        fits (Symmetry.act a (run s w)) u v ∧ u.length + v.length ≤ 21) :
    upper 23 := by
  intro s hs
  obtain ⟨w,hw,a,u,v,hv,hf,hc⟩ := supply s hs
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer (legal_run hs w) a 21
  have h := (solve_fits _ u v 21 hv hf hc).2
  exact prepend (ht.2 h) (by omega)

#print axioms generated_fits
#print axioms multi_slice_fit
#print axioms fits_eq
#print axioms solve_fits
#print axioms slice_of_fits
#print axioms upper_of_fits
#print axioms slice_append
#print axioms certificate
#print axioms transported
end Fto.Construct23.GuardCostedTransport
