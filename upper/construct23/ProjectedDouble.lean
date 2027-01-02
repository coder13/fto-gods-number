import ProjectedHead

/-! A second full B orbit from a priced, center-preserving loop.
    A correlated sticker-pair invariant separates the two physical orbits. -/
namespace Fto.Construct23.ProjectedDouble
open Fto Fto.Algebra Fto.Construct23.ProjectedHead
open Fto.Construct23.CheckerSideSwap Fto.Construct23.BOrbitKey
open Fto.Construct23.BOrbitForest Fto.Construct23.FullBPhysical
open Fto.Construct23.ArrivalUnion Fto.Construct23.Guard221Symmetry
open Fto.Construct23.GuardSideCodec Fto.Construct23.GuardPatternTransfer
open Fto.Construct23.B03Predecessors Fto.Construct23.SymmetryLegalTransfer

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

def loopWord : List Move := [10,12,3,4,2]
def other : State := run frame loopWord

/-- One orbit of ordered pairs of physical sites under B moves. -/
def pairSite (i : Fin 12) : Site × Site :=
  ([(0,36),(2,42),(4,39),(6,51),(9,40),(11,43),
    (13,37),(15,52),(16,53),(18,44),(20,38),(22,41)] :
      List (Site × Site)).getD i.val (0,0)

def clear (s : State) : Prop :=
  ∀ i : Fin 12, ¬ (s (pairSite i).1 = 0 ∧ s (pairSite i).2 = 37)

private theorem pair_closed : ∀ (m : Shift) (i : Fin 12), ∃ j : Fin 12,
    src (bmove m) (pairSite i).1 = (pairSite j).1 ∧
    src (bmove m) (pairSite i).2 = (pairSite j).2 := by
  decide +kernel

private theorem clear_step (s : State) (m : Shift) (hs : clear s) :
    clear (step s (bmove m)) := by
  intro i h
  obtain ⟨j,h1,h2⟩ := pair_closed m i
  apply hs j
  exact ⟨h1 ▸ h.1, h2 ▸ h.2⟩

private theorem clear_run (u : List Shift) (s : State) (hs : clear s) :
    clear (run s (u.map bmove)) := by
  induction u generalizing s with
  | nil => exact hs
  | cons m u ih => exact ih _ (clear_step s m hs)

private theorem frame_clear : clear frame := by
  unfold clear frame
  decide +kernel

private theorem other_unclear : ¬ clear other := by
  intro h
  apply h 3
  decide +kernel

theorem separate : ¬ Reaches frame other := by
  rintro ⟨w,hw,he⟩
  obtain ⟨u,hu⟩ := lift_word w hw
  have h := clear_run u frame frame_clear
  rw [hu, he] at h
  exact other_unclear h

private theorem frame_legal : legal frame := goal_legal ⟨3,rfl⟩
theorem other_legal : legal other := legal_run frame_legal _
private theorem loop_agrees : ∀ j, good j → other j = frame j := by
  unfold good other loopWord frame
  decide +kernel

/-- The second orbit uses the same head and selector. -/
noncomputable def pointOther (z : Shell.Index × Edge) : State :=
  Symmetry.act selector (run (atKey other z) (back headWord))

theorem other_selected (z : Shell.Index × Edge) :
    sliceMatch (nativeSlices 12) (pointOther z) := by
  intro i
  change Symmetry.col selector
    (run (atKey other z) (back headWord) (Symmetry.pos selector (slot false i))) = _
  rw [read_pull]
  have hs := agree (wordAt z.1 z.2) other loop_agrees _
    ((head_fits i).1)
  exact (congrArg (Symmetry.col selector) hs).trans (head_fits i).2

theorem other_cost (z : Shell.Index × Edge) : legal (pointOther z) ∧ within (pointOther z) 21 := by
  have hl : legal (run (atKey other z) (back headWord)) :=
    legal_run (show legal (atKey other z) from legal_run other_legal _) _
  have hb : within (run (atKey other z) (back headWord)) 21 := by
    refine ⟨headWord ++ back ((wordAt z.1 z.2).map bmove) ++ back loopWord, ?_, ?_⟩
    · rw [List.length_append, List.length_append, back_length, List.length_map,
          back_length]
      have hh : headWord.length = 5 := rfl
      have hl' : loopWord.length = 5 := rfl
      have := (wordAt_spec z.1 z.2).1
      omega
    · rw [run_append, run_append, undo_right]
      unfold atKey
      rw [ArrivalUnion.undo]
      change goal (run (run frame loopWord) (back loopWord))
      rw [ArrivalUnion.undo]
      exact ⟨3,rfl⟩
  exact ⟨(paired_transfer hl selector 21).1,
    Symmetry.expand (Symmetry.legal_labels hl) hb selector⟩

private theorem pos_surj : Function.Surjective (Symmetry.pos selector) := by
  unfold Function.Surjective selector
  decide +kernel
private theorem col_inj : ∀ a b : Site,
    Symmetry.col selector a.val = Symmetry.col selector b.val → a = b := by
  unfold selector
  decide +kernel

theorem reflect {s t : State} (hs : legal s) (ht : legal t)
    (he : Symmetry.act selector s = Symmetry.act selector t) : s = t := by
  funext i
  obtain ⟨j,hj⟩ := pos_surj i
  have hc := congrFun he j
  change Symmetry.col selector (s (Symmetry.pos selector j)) =
    Symmetry.col selector (t (Symmetry.pos selector j)) at hc
  rw [hj] at hc
  exact congrArg Fin.val (col_inj ⟨_, Symmetry.legal_labels hs i⟩
    ⟨_, Symmetry.legal_labels ht i⟩ hc)

theorem other_injective : Function.Injective pointOther := by
  intro z z' he
  have hl (z : Shell.Index × Edge) :=
    legal_run (show legal (atKey other z) from legal_run other_legal _) (back headWord)
  have hr := reflect (hl z) (hl z') he
  have hh := congrArg (fun s => run s headWord) hr
  rw [undo_right, undo_right] at hh
  exact atKey_injective other_legal hh

theorem apart (z z' : Shell.Index × Edge) : point headWord z ≠ pointOther z' := by
  intro he
  have h1 := legal_run (show legal (atKey frame z) from legal_run frame_legal _) (back headWord)
  have h2 := legal_run (show legal (atKey other z') from legal_run other_legal _) (back headWord)
  have hr := reflect h1 h2 he
  have hh := congrArg (fun s => run s headWord) hr
  rw [undo_right, undo_right] at hh
  have r : Reaches frame (atKey other z') := hh ▸ atKey_reaches frame z
  exact separate (reaches_trans r (reaches_symm (atKey_reaches other z')))

noncomputable def second : List State :=
  (List.finRange 933120).map (fun i => pointOther (index i))

theorem second_nodup : second.Nodup := by
  apply List.pairwise_map.mpr
  exact (List.nodup_finRange _).imp
    (fun h e => h (index_injective (other_injective e)))

noncomputable def both : List State := ProjectedHead.inventory headWord ++ second

theorem both_nodup : both.Nodup := by
  unfold both
  apply List.nodup_append.mpr
  refine ⟨ProjectedHead.inventory_nodup headWord, second_nodup, ?_⟩
  intro a ha b hb he
  change a ∈ (List.finRange 933120).map (fun i => point headWord (index i)) at ha
  change b ∈ (List.finRange 933120).map (fun i => pointOther (index i)) at hb
  obtain ⟨i,_,hi⟩ := List.mem_map.mp ha
  obtain ⟨j,_,hj⟩ := List.mem_map.mp hb
  exact apart (index i) (index j) (hi.trans (he.trans hj.symm))

theorem both_length : both.length = 1866240 := by
  change (ProjectedHead.inventory headWord ++ second).length = _
  rw [List.length_append, ProjectedHead.inventory_length]
  simp only [second, List.length_map, List.length_finRange]

theorem both_spec (s : State) (hs : s ∈ both) :
    legal s ∧ sliceMatch (nativeSlices 12) s ∧ within s 21 := by
  rcases List.mem_append.mp hs with h | h
  · obtain ⟨hl,hm,hw⟩ := inventory_spec headWord head_fits s h
    exact ⟨hl,hm,weaken hw (by decide)⟩
  · obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
    exact ⟨(other_cost _).1, other_selected _, (other_cost _).2⟩

#print axioms separate
#print axioms both_nodup
#print axioms both_spec
end Fto.Construct23.ProjectedDouble
