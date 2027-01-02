import ProjectedHead21

/-! Variable allocation for projected heads and zero-trit B tails. -/
namespace Fto.Construct23.ProjectedHeadScheme
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ProjectedHead21 Fto.Construct23.InterleavedProduct
open Fto.Construct23.IndependentPricedRuns Fto.Construct23.WeakSliceCore

noncomputable section
set_option maxHeartbeats 1600000

def startAt (d : Nat) (hd : d < 12) (c : Core d) : State :=
  run solved ((coreWord d hd c).map move)

def entryAt (d : Nat) (hd : d < 12) (c : Shell.Index) : Option Key :=
  if h : (Shell.reach c).testBit (Shell.addr d 0) = true then
    some (key (startAt d hd ⟨c,h⟩)) else none

def seedAt (d : Nat) (hd : d < 12) : List Key :=
  ((List.finRange 11520).filterMap (entryAt d hd)).eraseDups

theorem seedAt_iff (d : Nat) (hd : d < 12) (k : Key) :
    k ∈ seedAt d hd ↔ ∃ c : Core d, key (startAt d hd c) = k := by
  unfold seedAt
  rw [List.mem_eraseDups, List.mem_filterMap]
  constructor
  · rintro ⟨c,_,hc⟩
    unfold entryAt at hc
    split at hc
    · rename_i h
      exact ⟨⟨c,h⟩,Option.some.inj hc⟩
    · cases hc
  · rintro ⟨c,hc⟩
    refine ⟨c.val,List.mem_finRange _,?_⟩
    simp only [entryAt,dif_pos c.property,Option.some.injEq]
    exact hc

theorem projected_reach (d : Nat) (hd : d < 12) (n : Nat) (k : Key) :
    k ∈ reach (seedAt d hd) n ↔ ∃ (c : Core d) (w : List Move),
      w.length ≤ n ∧ key (run (startAt d hd c) w) = k := by
  rw [reach_iff]
  constructor
  · rintro ⟨j,hj,w,hw,he⟩
    obtain ⟨c,rfl⟩ := (seedAt_iff d hd j).1 hj
    exact ⟨c,w,hw,(advance_run _ _).symm.trans he⟩
  · rintro ⟨c,w,hw,he⟩
    exact ⟨key (startAt d hd c),(seedAt_iff _ _ _).2 ⟨c,rfl⟩,
      w,hw,(advance_run _ _).trans he⟩

def Head (d : Nat) (hd : d < 12) (n : Nat) :=
  {k : Key // k ∈ reach (seedAt d hd) n}

theorem pathExists (d : Nat) (hd : d < 12) (n : Nat) (h : Head d hd n) :
    ∃ z : Core d × List Move, z.2.length ≤ n ∧
      key (run (startAt d hd z.1) z.2) = h.val := by
  obtain ⟨c,w,hw,hk⟩ := (projected_reach d hd n _).1 h.property
  exact ⟨(c,w),hw,hk⟩

def path (d : Nat) (hd : d < 12) (n : Nat) (h : Head d hd n) :=
  Classical.choose (pathExists d hd n h)

def LiftOK (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) : Prop :=
  ∀ h, (l h).2.length ≤ n ∧ key (run (startAt d hd (l h).1) (l h).2) = h.val

theorem path_ok (d : Nat) (hd : d < 12) (n : Nat) : LiftOK d hd n (path d hd n) :=
  fun h => Classical.choose_spec (pathExists d hd n h)

def prefixWord (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) (h : Head d hd n) : List Move :=
  ((coreWord d hd (l h).1).map move) ++ (l h).2

def suffix (e : Nat) (he : e < 12) (c : Core e) : List Move :=
  (coreWord e he c).map bmove

def output (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) (e : Nat) (he : e < 12)
    (h : Head d hd n) (c : Core e) : State :=
  run (run solved (prefixWord d hd n l h)) (suffix e he c)

theorem suffix_fixed (e : Nat) (he : e < 12) (c : Core e) (s : State) :
    agree keep (run s (suffix e he c)) s := by
  have hf := b_fixed _ (core_spec e he c).2.2 s
  intro i hi
  rcases hi with hi | hi
  · exact hf.1 i hi
  · exact hf.2 i hi

theorem suffix_inj (e : Nat) (he : e < 12) : Function.Injective
    (fun c : Core e => cWord (coreWord e he c)) := by
  intro a b h
  apply Subtype.ext
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a.val) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b.val)
  rw [← (core_spec e he a).2.1, ← (core_spec e he b).2.1]
  exact congrArg Fto.Construct23.FingerprintFinite.key h

theorem output_key (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) (hl : LiftOK d hd n l)
    (e : Nat) (he : e < 12) (h : Head d hd n) (c : Core e) :
    key (output d hd n l e he h c) = h.val := by
  have hp : key (run solved (prefixWord d hd n l h)) = h.val := by
    simpa only [prefixWord,run_append,startAt] using (hl h).2
  exact ((key_iff _ _).2 (suffix_fixed e he c _)).trans hp

theorem output_injective (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) (hl : LiftOK d hd n l)
    (e : Nat) (he : e < 12) : Function.Injective
      (fun z : Head d hd n × Core e => output d hd n l e he z.1 z.2) := by
  rintro ⟨h,c⟩ ⟨h',c'⟩ eq
  have hh : h = h' := Subtype.ext ((output_key d hd n l hl e he h c).symm.trans
    ((congrArg key eq).trans (output_key d hd n l hl e he h' c')))
  subst h'
  have hc : c = c' := Fto.Construct23.PhysicalTipPairs.right_bshifts_injective
    (run solved (prefixWord d hd n l h)) (legal_run ⟨[],rfl⟩ _) _
    (suffix_inj e he) eq
  subst c'
  rfl

theorem output_bound (d : Nat) (hd : d < 12) (n : Nat)
    (l : Head d hd n → Core d × List Move) (hl : LiftOK d hd n l)
    (e : Nat) (he : e < 12) (h : Head d hd n) (c : Core e) :
    legal (output d hd n l e he h c) ∧ within (output d hd n l e he h c) (d+n+e) := by
  let p := prefixWord d hd n l h ++ suffix e he c
  have hc : p.length ≤ d+n+e := by
    have h1 := (core_spec d hd (l h).1).1
    have h2 := (hl h).1
    have h3 := (core_spec e he c).1
    simp only [p,prefixWord,suffix,List.length_append,List.length_map]
    omega
  have hp : output d hd n l e he h c = run solved p := by
    simp only [output,p,run_append]
  rw [hp]
  refine ⟨⟨p,rfl⟩, Fto.Construct23.ArrivalUnion.back p, ?_, ?_⟩
  · simpa only [Fto.Construct23.ArrivalUnion.back_length] using hc
  · rw [Fto.Construct23.ArrivalUnion.undo]
    exact Fto.Construct23.ArrivalUnion.solved_goal

/-- The projected lookup is necessary for every route of this shape,
    regardless of which representative the producer chooses. -/
theorem necessary (d : Nat) (hd : d < 12) (n e : Nat) (he : e < 12)
    (c : Core d) (w : List Move) (hw : w.length ≤ n) (b : Core e) :
    key (run (run (startAt d hd c) w) (suffix e he b)) ∈ reach (seedAt d hd) n := by
  rw [(key_iff _ _).2 (suffix_fixed e he b _)]
  exact (projected_reach d hd n _).2 ⟨c,w,hw,rfl⟩

#print axioms projected_reach
#print axioms output_injective
#print axioms output_bound
#print axioms necessary
end
end Fto.Construct23.ProjectedHeadScheme
