import NativeSliceBody

/-! The complete physical B orbit between the frozen head and tail.
    Unlike the fixed-trit slice, this family permits all 81 trits. -/
namespace Fto.Construct23.FullBPhysical
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.WeakSliceFiber
open Fto.Construct23.WeakSliceCore Fto.Construct23.SliceSymmetry
open Fto.Construct23.ArrivalUnion

set_option maxRecDepth 100000
set_option maxHeartbeats 0

private theorem hit (c : Shell.Index) (e : Edge) :
    (Shell.reach c).testBit (Shell.addr 11 e) = true := by
  rw [Shell.reach, Nat.testBit_or, Bool.or_eq_true]
  exact Or.inr ((by decide +kernel : ∀ e : Edge,
    (((2^81-1) <<< 891) : Nat).testBit (Shell.addr 11 e) = true) e)

noncomputable def wordAt (c : Shell.Index) (e : Edge) : List Shift :=
  Classical.choose (priced 11 (by decide) c e (hit c e))

theorem wordAt_spec (c : Shell.Index) (e : Edge) :
    (wordAt c e).length ≤ 11 ∧ cWord (wordAt c e) = Shell.perm c ∧
      eWord (wordAt c e) = e :=
  Classical.choose_spec (priced 11 (by decide) c e (hit c e))

noncomputable def point (z : Shell.Index × Edge) : State :=
  state ((wordAt z.1 z.2).map bmove)

theorem point_bound (z : Shell.Index × Edge) :
    legal (point z) ∧ within (point z) 16 :=
  covered _ (by
    intro m hm
    obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
    exact bmove_onB k)

private theorem tip_separates : ∀ i j : Tip,
    (∀ r : Fin 3, run (frame 1) head (bTip r i) =
      run (frame 1) head (bTip r j)) → i = j := by decide +kernel

private theorem edge_separates : ∀ (f : Fin 4) (i j : Fin 3),
    run (frame 1) head (edgeRing f i) = run (frame 1) head (edgeRing f j) →
      i = j := by decide +kernel

private theorem offset_separates : ∀ e d : Edge,
    (∀ f, offset e f = offset d f) → e = d := by decide +kernel

/-- Equality of actual endpoints determines both the edge trit and the
    full corner action. Repeated center colors are allowed. -/
theorem point_injective : Function.Injective point := by
  rintro ⟨c,e⟩ ⟨d,f⟩ h
  have hmid : run (run (frame 1) head) ((wordAt c e).map bmove) =
      run (run (frame 1) head) ((wordAt d f).map bmove) := by
    have hh := congrArg (fun s => run s (back tail)) h
    simp only [point, state, run_append, ArrivalUnion.undo] at hh
    exact hh
  have he : e = f := by
    apply offset_separates
    intro k
    have hh := congrFun hmid (edgeRing k 0)
    rw [edge_ring, edge_ring, (wordAt_spec c e).2.2,
      (wordAt_spec d f).2.2] at hh
    exact edge_separates k _ _ (by simpa using hh)
  have hc : c = d := by
    have hw : cWord (wordAt c e) = cWord (wordAt d f) := by
      funext i
      apply tip_separates
      intro r
      have hh := congrFun hmid (bTip r i)
      rw [WeakSliceCore.tips, WeakSliceCore.tips] at hh
      exact hh
    apply Fto.Construct23.FingerprintOrdering.key_injective
    change Fto.Construct23.FingerprintFinite.key (Shell.perm c) =
      Fto.Construct23.FingerprintFinite.key (Shell.perm d)
    rw [← (wordAt_spec c e).2.1, ← (wordAt_spec d f).2.1, hw]
  exact Prod.ext hc he

/-- Exact image of arbitrary B words at this entrance and exit. -/
theorem image_iff (s : State) :
    (∃ v : List Shift, state (v.map bmove) = s) ↔
      ∃ z : Shell.Index × Edge, point z = s := by
  constructor
  · rintro ⟨v,hv⟩
    obtain ⟨c,hc⟩ := Shell.represented HA.valid v
    refine ⟨(c,eWord v), ?_⟩
    have h := same_run ((wordAt_spec c (eWord v)).2.1.trans hc)
      (wordAt_spec c (eWord v)).2.2
      (run (frame 1) head) (bounded_run _ (frame_bounded 1) head)
    change state (((wordAt c (eWord v)).map bmove)) = s
    rw [← hv]
    unfold state
    simp only [run_append]
    exact congrArg (fun t => run t tail) h
  · rintro ⟨⟨c,e⟩,h⟩
    exact ⟨wordAt c e,h⟩

/-- The literal selected slice cuts this full orbit at exactly trit 6. -/
theorem point_slice (z : Shell.Index × Edge) :
    inSlice (point z) ↔ z.2 = 6 := by
  change inSlice (state ((wordAt z.1 z.2).map bmove)) ↔ _
  rw [Fto.Construct23.SliceTrits.slice_exact, (wordAt_spec z.1 z.2).2.2,
    Fto.Construct23.SliceTrits.selected_trit]

theorem point_six (c : Shell.Index) : point (c,6) = state (middle c) := by
  have h := same_run
    ((wordAt_spec c 6).2.1.trans (word_spec c).2.1.symm)
    ((wordAt_spec c 6).2.2.trans
      (Fto.Construct23.SliceTrits.selected_trit.symm.trans (word_spec c).2.2.symm))
    (run (frame 1) head) (bounded_run _ (frame_bounded 1) head)
  unfold point state middle
  simp only [run_append]
  exact congrArg (fun s => run s tail) h

/-- The intersection is exact, including the actual physical states. -/
theorem slice_image (s : State) :
    ((∃ v : List Shift, state (v.map bmove) = s) ∧ inSlice s) ↔
      ∃ c : Shell.Index, state (middle c) = s := by
  constructor
  · rintro ⟨hv,hs⟩
    obtain ⟨⟨c,e⟩,he⟩ := (image_iff s).mp hv
    have h : e = 6 := (point_slice (c,e)).mp (he ▸ hs)
    subst e
    exact ⟨c,(point_six c).symm.trans he⟩
  · rintro ⟨c,hc⟩
    exact ⟨⟨word c,hc⟩,hc ▸ middle_slice c⟩

/-- Charge access to any state in the full indexed orbit. -/
theorem access {s : State} (hs : legal s) (w : List Move) (a : Symmetry.Index)
    (z : Shell.Index × Edge)
    (h : Symmetry.act a (Fto.Construct23.NativeSliceLink.nativeRun s w) = point z) :
    within s (w.length + 16) := by
  rw [Fto.Construct23.NativeSliceLink.run_link] at h
  have ht := Fto.Construct23.SymmetryLegalTransfer.paired_transfer
    (legal_run hs w) a 16
  have hw := (point_bound z).2
  rw [← h] at hw
  exact prepend (ht.2 hw) (by omega)

def index (i : Fin 933120) : Shell.Index × Edge :=
  (Fin.ofNat 11520 (i.val / 81), Fin.ofNat 81 (i.val % 81))

theorem index_injective : Function.Injective index := by
  intro i j h
  have a := congrArg (fun z : Shell.Index × Edge => z.1.val) h
  have b := congrArg (fun z : Shell.Index × Edge => z.2.val) h
  change (i.val / 81) % 11520 = (j.val / 81) % 11520 at a
  change (i.val % 81) % 81 = (j.val % 81) % 81 at b
  apply Fin.ext
  have := i.isLt
  have := j.isLt
  omega

noncomputable def indexed (i : Fin 933120) : State := point (index i)

theorem full_orbit :
    (((List.finRange 933120).map indexed).Nodup ∧
      ((List.finRange 933120).map indexed).length = 933120) ∧
      ∀ s ∈ (List.finRange 933120).map indexed, legal s ∧ within s 16 := by
  have inj : Function.Injective indexed := point_injective.comp index_injective
  refine ⟨⟨GuardCoreOrbit.distinct_images _ _ (List.nodup_finRange _) inj, by simp⟩, ?_⟩
  intro s hs
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp hs
  exact point_bound _

#print axioms point_slice
#print axioms point_six
#print axioms slice_image
#print axioms access
#print axioms point_injective
#print axioms image_iff
#print axioms full_orbit
end Fto.Construct23.FullBPhysical
