import NativeIndexedAccess
import Fto.Lower.LegalCoordinates

/-! Exact physical recognition of the fixed-trit certificate.
    The two corner copies determine the core index. Twelve B-face
    centers follow its tip action, and the other base sites depend
    only on the trit or are fixed. -/
namespace Fto.Construct23.NativeSliceBody
open Fto Fto.Algebra Fto.Fibre Fto.Lower.LegalCoordinates
open Fto.Construct23.CheckerSideSwap Fto.Construct23.ElevenBlocks
open Fto.Construct23.WeakSliceFiber Fto.Construct23.WeakSliceCore
open Fto.Construct23.SliceSymmetry Fto.Construct23.NativeSliceLink

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem fixed_read (w : List Shift) (s : State) (i : Site)
    (h : ∀ m : Shift, src (bmove m) i = i) :
    run s (w.map bmove) i = s i := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s (bmove m)) (w.map bmove) i = s i
    rw [ih]
    exact congrArg s (h m)

private theorem corner_tip_unique : ∀ i j : Tip,
    (∀ r : Fin 2, run (frame 1) head (bTip (Fin.ofNat 3 r.val) i) =
      run (frame 1) head (bTip (Fin.ofNat 3 r.val) j)) → i = j := by
  decide +kernel

private theorem tip_in_corners : ∀ (r : Fin 2) (i : Tip),
    ∃ j : Site, j.val < 24 ∧ pull tail j = bTip (Fin.ofNat 3 r.val) i := by
  decide +kernel

/-- The two corner copies of the B action determine its entire tip
    permutation in this physical frame. -/
theorem corners_injective {c d : Shell.Index}
    (h : sameCorners (state (middle c)) (state (middle d))) : c = d := by
  have e : cWord (word c) = cWord (word d) := by
    funext i
    apply corner_tip_unique
    intro r
    obtain ⟨j,hj,hp⟩ := tip_in_corners r i
    have hh := h j hj
    change run (frame 1) (head ++ (middle c ++ tail)) j =
      run (frame 1) (head ++ (middle d ++ tail)) j at hh
    simp only [middle, run_append] at hh
    rw [read_pull (run (run (frame 1) head) ((word c).map bmove)) tail j,
      read_pull (run (run (frame 1) head) ((word d).map bmove)) tail j, hp,
      WeakSliceCore.tips, WeakSliceCore.tips] at hh
    exact hh
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm d)
  rw [← (word_spec c).2.1, ← (word_spec d).2.1, e]

/-- Finite self-injection is onto. The proof uses only the length and
    no-duplicate property of the complete list of indices. -/
private theorem fin_surj {n : Nat} (f : Fin n → Fin n) (hf : Function.Injective f) :
    Function.Surjective f := by
  classical
  intro y
  by_cases hn : ∃ x, f x = y
  · exact hn
  · have hd : ((List.finRange n).map f).Nodup := by
      apply List.pairwise_map.mpr
      exact (List.nodup_finRange n).imp (fun h eq => h (hf eq))
    have hy : y ∉ (List.finRange n).map f := by
      intro h
      obtain ⟨x,_,hx⟩ := List.mem_map.mp h
      exact hn ⟨x,hx⟩
    have hd' : (y :: (List.finRange n).map f).Nodup :=
      List.nodup_cons.mpr ⟨hy,hd⟩
    have sub : y :: (List.finRange n).map f ⊆ List.finRange n :=
      fun _ _ => List.mem_finRange _
    have := hd'.length_le_of_subset sub
    simp only [List.length_cons, List.length_map, List.length_finRange] at this
    omega

/-- The 11,520 cores exhaust the legal corner projections, with a unique
    index for every legal state's corner stickers. -/
theorem corner_catalogue (s : State) (hs : legal s) :
    ∃ c : Shell.Index, sameCorners s (state (middle c)) ∧
      ∀ d, sameCorners s (state (middle d)) → d = c := by
  classical
  have legal_c (c : Shell.Index) : legal (state (middle c)) :=
    (covered _ (middle_onB c)).1
  let rank := fun c => cornerRank _ (legal_c c)
  have inj : Function.Injective rank := by
    intro c d h
    apply corners_injective
    intro i hi
    have a := cornerRank_spec _ (legal_c c) i hi
    have b := cornerRank_spec _ (legal_c d) i hi
    change cornerRank _ _ = cornerRank _ _ at h
    rw [h] at a
    exact a.trans b.symm
  obtain ⟨c,hc⟩ := fin_surj rank inj (cornerRank s hs)
  have eq : sameCorners s (state (middle c)) := by
    intro i hi
    have a := cornerRank_spec _ (legal_c c) i hi
    have b := cornerRank_spec s hs i hi
    change cornerRank _ _ = cornerRank _ _ at hc
    rw [hc] at a
    exact b.trans a.symm
  refine ⟨c,eq,?_⟩
  intro d hd
  apply corners_injective
  exact fun i hi => (hd i hi).symm.trans (eq i hi)

/-- The twelve B-face centers follow the same labelled permutation as the
    corner tips. All other base sites are fixed or depend only on the trit. -/
private theorem base_partition : ∀ j : Site, 24 ≤ j.val →
    (∃ k : Tip, pull tail j = bTip 2 k) ∨
    (∃ f : Fin 4, ∃ k : Fin 3, pull tail j = bRing f k) ∨
    (∃ f : Fin 4, ∃ k : Fin 3, pull tail j = edgeRing f k) ∨
    (∀ m : Shift, src (bmove m) (pull tail j) = pull tail j) := by
  decide +kernel

def offTips (s : State) : Prop := ∀ j : Site, 24 ≤ j.val →
  (¬ ∃ k : Tip, pull tail j = bTip 2 k) → s j = state controlMid j

def onTips (s : State) (c : Shell.Index) : Prop := ∀ j : Site, 24 ≤ j.val →
  ∀ k : Tip, pull tail j = bTip 2 k →
    s j = run (frame 1) head (bTip 2 (cWord (word c) k))

theorem core_off (c : Shell.Index) : offTips (state (middle c)) := by
  intro j hj hn
  change run (frame 1) (head ++ (middle c ++ tail)) j =
    run (frame 1) (head ++ (controlMid ++ tail)) j
  simp only [run_append]
  rw [read_pull (run (run (frame 1) head) (middle c)) tail j,
    read_pull (run (run (frame 1) head) controlMid) tail j]
  rcases base_partition j hj with hk | ⟨f,k,hk⟩ | ⟨f,k,hk⟩ | hk
  · exact (hn hk).elim
  · rw [hk, middle, ← control_moves, WeakSliceCore.rings, WeakSliceCore.rings,
      (word_spec c).2.2]
  · rw [hk, middle, ← control_moves, edge_ring, edge_ring, (word_spec c).2.2]
  · unfold middle
    rw [fixed_read _ _ _ hk, ← control_moves, fixed_read _ _ _ hk]

theorem core_on (c : Shell.Index) : onTips (state (middle c)) c := by
  intro j hj k hk
  change run (frame 1) (head ++ (middle c ++ tail)) j = _
  simp only [run_append]
  rw [read_pull, hk]
  exact WeakSliceCore.tips (word c) _ 2 k

/-- Exact reduced test. The corner projection selects a unique index;
    the remaining checks use one fixed off-tip reference and the twelve
    center-tip values predicted by that index's permutation. -/
theorem reduced_iff (s : State) :
    (∃ c : Shell.Index, sameCorners s (state (middle c)) ∧
      offTips s ∧ onTips s c) ↔ ∃ c : Shell.Index, s = state (middle c) := by
  constructor
  · rintro ⟨c,hc,ho,ht⟩
    refine ⟨c,funext ?_⟩
    intro j
    by_cases hj : j.val < 24
    · exact hc j hj
    rcases base_partition j (by omega) with ⟨k,hk⟩ | h
    · exact (ht j (by omega) k hk).trans (core_on c j (by omega) k hk).symm
    · have hn : ¬ ∃ k : Tip, pull tail j = bTip 2 k := by
        rintro ⟨k,hk⟩
        -- Distinct physical B orbits are disjoint.
        have sep : ∀ k f l, bTip 2 k ≠ bRing f l ∧ bTip 2 k ≠ edgeRing f l := by
          decide +kernel
        have moving : ∀ k : Tip, ∃ m : Shift, src (bmove m) (bTip 2 k) ≠ bTip 2 k := by
          decide +kernel
        rcases h with ⟨f,l,hl⟩ | ⟨f,l,hl⟩ | h
        · exact (sep k f l).1 (hk.symm.trans hl)
        · exact (sep k f l).2 (hk.symm.trans hl)
        · obtain ⟨m,hm⟩ := moving k
          exact hm (by rw [← hk]; exact h m)
      exact (ho j (by omega) hn).trans (core_off c j (by omega) hn).symm
  · rintro ⟨c,rfl⟩
    exact ⟨c,fun _ _ => rfl,core_off c,core_on c⟩

/-- Test the remaining physical sites against the unique core selected by
    the corners. This includes the coupled B-center permutation. -/
def fits (s : State) : Prop :=
  ∃ c : Shell.Index, sameCorners s (state (middle c)) ∧
    sameBase s (state (middle c))

theorem fit_bound (s : State) (h : fits s) : legal s ∧ within s 16 := by
  obtain ⟨c,hc,hb⟩ := h
  have eq : s = state (middle c) := by
    funext i
    by_cases hi : i.val < 24
    · exact hc i hi
    · exact hb i (by omega)
  rw [eq]
  exact covered _ (middle_onB c)

theorem fit_exact (s : State) :
    fits s ↔ ∃ c : Shell.Index, s = state (middle c) := by
  constructor
  · rintro ⟨c,hc,hb⟩
    refine ⟨c,funext ?_⟩
    intro i
    by_cases hi : i.val < 24
    · exact hc i hi
    · exact hb i (by omega)
  · rintro ⟨c,rfl⟩
    exact ⟨c,fun _ _ => rfl,fun _ _ => rfl⟩

/-- On legal states, the unique corner index reduces membership to the
    off-tip reference and the twelve predicted center readings. -/
theorem legal_test (s : State) (hs : legal s) :
    fits s ↔ ∀ c : Shell.Index, sameCorners s (state (middle c)) →
      offTips s ∧ onTips s c := by
  constructor
  · rintro ⟨c,hc,hb⟩ d hd
    have eq := corners_injective (fun i hi => (hc i hi).symm.trans (hd i hi))
    subst d
    have es : s = state (middle c) := by
      funext i
      by_cases hi : i.val < 24
      · exact hc i hi
      · exact hb i (by omega)
    rw [es]
    exact ⟨core_off c,core_on c⟩
  · intro h
    obtain ⟨c,hc,_⟩ := corner_catalogue s hs
    obtain ⟨ho,ht⟩ := h c hc
    obtain ⟨d,hd⟩ := (reduced_iff s).mp ⟨c,hc,ho,ht⟩
    exact ⟨d,fun _ _ => by rw [hd],fun _ _ => by rw [hd]⟩

/-- Charge native-model access to the physically recognized family. -/
theorem access_fit {s : State} (hs : legal s) (w : List Move)
    (a : Symmetry.Index) (h : fits (Symmetry.act a (nativeRun s w))) :
    within s (w.length + 16) := by
  rw [run_link] at h
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a 16
  exact prepend (ht.2 (fit_bound _ h).2) (by omega)

/-- The reduced physical test is sufficient without a separately supplied
    full-state equality. -/
theorem reduced_bound (s : State)
    (h : ∃ c : Shell.Index, sameCorners s (state (middle c)) ∧
      offTips s ∧ onTips s c) : legal s ∧ within s 16 := by
  apply fit_bound
  obtain ⟨c,hc,ho,ht⟩ := h
  obtain ⟨d,hd⟩ := (reduced_iff s).mp ⟨c,hc,ho,ht⟩
  exact ⟨d,fun _ _ => by rw [hd],fun _ _ => by rw [hd]⟩

/-- A legal member of the literal slice outside this particular image.
    The extra B move fixes the selected sites but changes edge site 29. -/
def outside : State := run (readSite sample) [bmove 0]

theorem outside_legal : legal outside :=
  legal_run sample_bound.1 [bmove 0]

theorem outside_slice : inSlice outside := by
  intro j
  change readSite sample (src (bmove 0) (slot j)) = color j
  exact (by decide +kernel : ∀ k : Fin 12,
    readSite sample (src (bmove 0) (slot k)) = color k) j

/-- This missed state is easy by a different charged route. -/
theorem outside_bound : within outside 14 := by
  obtain ⟨w,hw,hg⟩ := sample_bound.2
  refine ⟨ArrivalUnion.back [bmove 0] ++ w, ?_, ?_⟩
  · rw [List.length_append, ArrivalUnion.back_length]
    have : ([bmove 0] : List Move).length = 1 := rfl
    omega
  · change goal (run (run (readSite sample) [bmove 0])
        (ArrivalUnion.back [bmove 0] ++ w))
    rw [run_append, ArrivalUnion.undo]
    exact hg

theorem outside_not_fit : ¬ fits outside := by
  rintro ⟨c,_,hb⟩
  have h := hb 29 (by decide)
  have hn : ¬ ∃ k : Tip, pull tail 29 = bTip 2 k := by decide +kernel
  have e := (core_off c) 29 (by decide) hn
  have bad : outside 29 ≠ state controlMid 29 := by
    change readSite sample (src (bmove 0) 29) ≠ state controlMid 29
    rw [control_link]
    decide +kernel
  exact bad (h.trans e)

#print axioms legal_test
#print axioms outside_bound
#print axioms reduced_bound
#print axioms outside_legal
#print axioms outside_slice
#print axioms outside_not_fit
#print axioms core_off
#print axioms core_on
#print axioms reduced_iff
#print axioms corners_injective
#print axioms corner_catalogue
#print axioms fit_bound
#print axioms fit_exact
#print axioms access_fit
end Fto.Construct23.NativeSliceBody
