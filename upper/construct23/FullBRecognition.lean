import FullBPhysical

/-! Recognition of the complete indexed B orbit by a corner index and a
    trit, with exact full-state checks after selecting the corner index. -/
namespace Fto.Construct23.FullBRecognition
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Fibre
open Fto.Construct23.ElevenBlocks Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore Fto.Construct23.NativeSliceBody
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion
open Fto.Construct23.NativeSliceLink
open Fto.Construct23.SliceSymmetry

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem corner_sources : ∀ j : Site, j.val < 24 →
    ∃ r : Fin 3, ∃ k : Tip, pull tail j = bTip r k := by
  decide +kernel

/-- The trit cannot change the corner projection at a fixed core. -/
theorem point_corners (c : Shell.Index) (e : Edge) :
    sameCorners (point (c,e)) (state (middle c)) := by
  intro j hj
  obtain ⟨r,k,hk⟩ := corner_sources j hj
  change run (frame 1) (head ++ (((wordAt c e).map bmove) ++ tail)) j =
    run (frame 1) (head ++ (middle c ++ tail)) j
  simp only [run_append]
  rw [read_pull (run (run (frame 1) head) _) tail j,
      read_pull (run (run (frame 1) head) _) tail j, hk]
  unfold middle
  rw [WeakSliceCore.tips, WeakSliceCore.tips, (wordAt_spec c e).2.1, (word_spec c).2.1]

/-- On legal states, the corners select exactly one core, before any trit
    search or full-state equality checks. -/
theorem recognize (s : State) (hs : legal s) :
    (∃ z : Shell.Index × Edge, point z = s) ↔
      ∀ c : Shell.Index, sameCorners s (state (middle c)) →
        ∃ e : Edge, sameBase s (point (c,e)) := by
  constructor
  · rintro ⟨⟨d,e⟩,hd⟩ c hc
    have hdc : d = c := corners_injective (by
      intro i hi
      exact ((point_corners d e i hi).symm.trans
        ((congrFun hd i).trans (hc i hi))))
    subst d
    exact ⟨e, fun i _ => (congrFun hd i).symm⟩
  · intro h
    obtain ⟨c,hc,_⟩ := corner_catalogue s hs
    obtain ⟨e,he⟩ := h c hc
    refine ⟨(c,e),funext ?_⟩
    intro i
    by_cases hi : i.val < 24
    · exact (point_corners c e i hi).trans (hc i hi).symm
    · exact (he i (by omega)).symm

/-- Unique recognition with full base verification. -/
theorem unique_recognize (s : State) :
    (∃ z : Shell.Index × Edge, point z = s) →
      ∃ z : Shell.Index × Edge, point z = s ∧ ∀ y, point y = s → y = z := by
  rintro ⟨z,hz⟩
  exact ⟨z,hz,fun y hy => point_injective (hy.trans hz.symm)⟩

/-- A successful reduced test supplies the charged physical certificate. -/
theorem recognize_bound (s : State) (hs : legal s)
    (h : ∀ c : Shell.Index, sameCorners s (state (middle c)) →
      ∃ e : Edge, sameBase s (point (c,e))) :
    legal s ∧ within s 16 := by
  obtain ⟨z,hz⟩ := (recognize s hs).mpr h
  rw [← hz]
  exact point_bound z

/-- The twelve edge-ring readings identify the trit without knowing the
    corner action. The pullback accounts for the fixed physical exit. -/
def tritFits (s : State) (e : Edge) : Prop :=
  ∀ (j : Site) (f : Fin 4) (k : Fin 3), pull tail j = edgeRing f k →
    s j = run (frame 1) head (edgeRing f (k + offset e f))

private theorem edge_preimage : ∀ (f : Fin 4) (k : Fin 3),
    ∃ j : Site, pull tail j = edgeRing f k := by
  decide +kernel

private theorem edge_separates : ∀ (f : Fin 4) (i j : Fin 3),
    run (frame 1) head (edgeRing f i) = run (frame 1) head (edgeRing f j) →
      i = j := by decide +kernel

private theorem offset_separates : ∀ e d : Edge,
    (∀ f, offset e f = offset d f) → e = d := by decide +kernel

theorem point_trit (c : Shell.Index) (e : Edge) : tritFits (point (c,e)) e := by
  intro j f k hk
  change run (frame 1) (head ++ (((wordAt c e).map bmove) ++ tail)) j = _
  simp only [run_append]
  rw [read_pull, hk, SliceSymmetry.edge_ring, (wordAt_spec c e).2.2]

theorem trit_unique {s : State} {e d : Edge} (he : tritFits s e)
    (hd : tritFits s d) : e = d := by
  apply offset_separates
  intro f
  obtain ⟨j,hj⟩ := edge_preimage f 0
  have h := (he j f 0 hj).symm.trans (hd j f 0 hj)
  simpa using edge_separates f _ _ h

/-- A unique corner index and a unique edge trit suffice to select the
    candidate. The remaining base comparison checks all other physical
    readings, including repeated center colors. -/
theorem indexed_test (s : State) (hs : legal s) :
    (∃ z : Shell.Index × Edge, point z = s) ↔
      ∀ c : Shell.Index, sameCorners s (state (middle c)) →
        ∃ e : Edge, tritFits s e ∧ sameBase s (point (c,e)) := by
  constructor
  · intro h c hc
    obtain ⟨⟨d,e⟩,hd⟩ := h
    have hdc : d = c := corners_injective (by
      intro i hi
      exact ((point_corners d e i hi).symm.trans
        ((congrFun hd i).trans (hc i hi))))
    subst d
    exact ⟨e, hd ▸ point_trit c e, fun i _ => (congrFun hd i).symm⟩
  · intro h
    obtain ⟨c,hc,_⟩ := corner_catalogue s hs
    obtain ⟨e,_,he⟩ := h c hc
    refine ⟨(c,e),funext ?_⟩
    intro i
    by_cases hi : i.val < 24
    · exact (point_corners c e i hi).trans (hc i hi).symm
    · exact (he i (by omega)).symm

theorem indexed_bound (s : State) (hs : legal s)
    (h : ∀ c : Shell.Index, sameCorners s (state (middle c)) →
      ∃ e : Edge, tritFits s e ∧ sameBase s (point (c,e))) :
    legal s ∧ within s 16 := by
  obtain ⟨z,hz⟩ := (indexed_test s hs).mpr h
  rw [← hz]
  exact point_bound z

/-- Access is charged before the 16-turn family bound. The test is on
    the complete transported state, using the native/physical bridge. -/
theorem access {s : State} (hs : legal s) (w : List Move) (a : Symmetry.Index)
    (h : ∀ c : Shell.Index,
      sameCorners (Symmetry.act a (nativeRun s w)) (state (middle c)) →
      ∃ e : Edge, tritFits (Symmetry.act a (nativeRun s w)) e ∧
        sameBase (Symmetry.act a (nativeRun s w)) (point (c,e))) :
    within s (w.length + 16) := by
  rw [run_link] at h
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a 16
  have hb := (indexed_bound _ ht.1 h).2
  exact prepend (ht.2 hb) (by omega)

/-- Link the first frozen native sample to this full-orbit test. -/
theorem sample_recognized :
    ∃ z : Shell.Index × Edge, point z = readSite sample := by
  obtain ⟨c,hc⟩ := Fto.Construct23.NativeIndexedAccess.sample_indexed
  refine ⟨(c,6), ?_⟩
  rw [point_six, ← hc, nativeCore_eq]

#print axioms access
#print axioms sample_recognized
#print axioms point_trit
#print axioms trit_unique
#print axioms indexed_test
#print axioms indexed_bound
#print axioms point_corners
#print axioms recognize
#print axioms unique_recognize
#print axioms recognize_bound
end Fto.Construct23.FullBRecognition
