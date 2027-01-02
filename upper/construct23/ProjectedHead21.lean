import LongHeadRecognition

/-! Projected reach for a 9 + 8 + 4 charged schedule. -/
namespace Fto.Construct23.ProjectedHead21
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct Fto.Construct23.WeakSliceCore
open Fto.Construct23.IndependentPricedRuns
set_option maxHeartbeats 1600000

def keep (i : Site) : Prop := Projection.edge i ∨ Projection.centre true i
instance (i : Site) : Decidable (keep i) := by unfold keep; infer_instance

theorem keep_stable (m : Move) (i : Site) (h : keep i) : keep (src m i) := by
  rcases h with h | h
  · exact Or.inl ((Projection.stable false m i).1 h)
  · exact Or.inr ((Projection.stable true m i).2 h)

abbrev Key := List Nat
def key (s : State) : Key :=
  (List.finRange 60).map fun i => if keep i then s i else 0

private theorem read_key (s : State) (i : Site) :
    (key s).getD i.val 0 = if keep i then s i else 0 := by
  unfold key
  rw [List.getD_eq_getElem?_getD, List.getElem?_map,
    List.getElem?_eq_getElem (by simp)]
  simp only [Option.map_some, Option.getD_some, List.getElem_finRange]
  rfl

def advance (k : Key) (m : Move) : Key :=
  (List.finRange 60).map fun i => if keep i then k.getD (src m i).val 0 else 0

theorem advance_key (s : State) (m : Move) : advance (key s) m = key (step s m) := by
  unfold advance key
  apply List.map_congr_left
  intro i hi
  by_cases h : keep i
  · simp only [if_pos h]
    change (key s).getD (src m i).val 0 = s (src m i)
    rw [read_key, if_pos (keep_stable m i h)]
  · simp only [if_neg h]

theorem key_iff (s t : State) : key s = key t ↔ agree keep s t := by
  constructor
  · intro h i hi
    have hh := congrArg (fun k : Key => k.getD i.val 0) h
    simpa only [read_key, if_pos hi] using hh
  · intro h
    unfold key
    apply List.map_congr_left
    intro i hi
    by_cases hk : keep i
    · simp only [if_pos hk, h i hk]
    · simp only [if_neg hk]

/-- Reachability on projected keys, keeping all keys reached in at most n
    arbitrary turns. Deduplication preserves membership. -/
def reach (seed : List Key) : Nat → List Key
  | 0 => seed.eraseDups
  | n+1 => ((reach seed n) ++
      (reach seed n).flatMap (fun k => (List.finRange 16).map (advance k))).eraseDups

theorem advance_run (s : State) (w : List Move) :
    w.foldl advance (key s) = key (run s w) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change w.foldl advance (advance (key s) m) = _
    rw [advance_key]
    exact ih (step s m)

theorem reach_iff (seed : List Key) (n : Nat) (k : Key) :
    k ∈ reach seed n ↔ ∃ j ∈ seed, ∃ w : List Move,
      w.length ≤ n ∧ w.foldl advance j = k := by
  induction n generalizing k with
  | zero =>
    simp only [reach, List.mem_eraseDups]
    constructor
    · intro h
      exact ⟨k,h,[],by simp,rfl⟩
    · rintro ⟨j,h,w,hw,he⟩
      have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
      subst w
      exact he ▸ h
  | succ n ih =>
    rw [reach, List.mem_eraseDups, List.mem_append, List.mem_flatMap]
    constructor
    · rintro (h | ⟨j,hj,hk⟩)
      · obtain ⟨j,hj,w,hw,he⟩ := (ih k).1 h
        exact ⟨j,hj,w,by omega,he⟩
      · obtain ⟨m,_,hm⟩ := List.mem_map.mp hk
        obtain ⟨l,hl,w,hw,he⟩ := (ih j).1 hj
        refine ⟨l,hl,w ++ [m],by simp; omega,?_⟩
        simp only [List.foldl_append, List.foldl_cons, List.foldl_nil, he]
        exact hm
    · rintro ⟨j,hj,w,hw,he⟩
      rcases List.eq_nil_or_concat w with h | ⟨w',m,h⟩
      · subst w
        left
        exact (ih k).2 ⟨j,hj,[],by simp,he⟩
      · subst w
        simp only [List.concat_eq_append] at hw he
        right
        refine ⟨w'.foldl advance j, (ih _).2 ⟨j,hj,w',?_,rfl⟩, ?_⟩
        · simp only [List.length_append, List.length_cons, List.length_nil] at hw
          omega
        · apply List.mem_map.mpr
          refine ⟨m,List.mem_finRange m,?_⟩
          simpa only [List.foldl_append, List.foldl_cons, List.foldl_nil] using he

noncomputable section
abbrev Core (d : Nat) := {c : Shell.Index //
  (Shell.reach c).testBit (Shell.addr d 0) = true}

noncomputable def coreWord (d : Nat) (hd : d < 12) (c : Core d) : List Shift :=
  Classical.choose (priced d hd c.val 0 c.property)

theorem core_spec (d : Nat) (hd : d < 12) (c : Core d) :
    (coreWord d hd c).length ≤ d ∧ cWord (coreWord d hd c) = Shell.perm c.val ∧
      eWord (coreWord d hd c) = 0 := Classical.choose_spec (priced d hd c.val 0 c.property)

def start (c : Core 9) : State := run solved ((coreWord 9 (by decide) c).map move)

def entry (c : Shell.Index) : Option Key :=
  if h : (Shell.reach c).testBit (Shell.addr 9 0) = true then
    some (key (start ⟨c,h⟩)) else none

def seeds : List Key := ((List.finRange 11520).filterMap entry).eraseDups

theorem seed_iff (k : Key) : k ∈ seeds ↔ ∃ c : Core 9, key (start c) = k := by
  unfold seeds
  rw [List.mem_eraseDups, List.mem_filterMap]
  constructor
  · rintro ⟨c,_,hc⟩
    unfold entry at hc
    split at hc
    · rename_i h
      exact ⟨⟨c,h⟩,Option.some.inj hc⟩
    · cases hc
  · rintro ⟨c,hc⟩
    refine ⟨c.val,List.mem_finRange _,?_⟩
    simp only [entry, dif_pos c.property, Option.some.injEq]
    exact hc

theorem head_reach (k : Key) :
    k ∈ reach seeds 8 ↔ ∃ (c : Core 9) (w : List Move),
      w.length ≤ 8 ∧ key (run (start c) w) = k := by
  rw [reach_iff]
  constructor
  · rintro ⟨j,hj,w,hw,he⟩
    obtain ⟨c,rfl⟩ := (seed_iff j).1 hj
    exact ⟨c,w,hw,(advance_run _ _).symm.trans he⟩
  · rintro ⟨c,w,hw,he⟩
    exact ⟨key (start c),(seed_iff _).2 ⟨c,rfl⟩,w,hw,(advance_run _ _).trans he⟩

def Head := {k : Key // k ∈ reach seeds 8}
theorem routeExists (h : Head) : ∃ z : Core 9 × List Move,
    z.2.length ≤ 8 ∧ key (run (start z.1) z.2) = h.val := by
  obtain ⟨c,w,hw,hk⟩ := (head_reach _).1 h.property
  exact ⟨(c,w),hw,hk⟩

def route (h : Head) : Core 9 × List Move := Classical.choose (routeExists h)
theorem route_spec (h : Head) :
    (route h).2.length ≤ 8 ∧ key (run (start (route h).1) (route h).2) = h.val :=
  Classical.choose_spec (routeExists h)

def headWord (h : Head) : List Move :=
  (coreWord 9 (by decide) (route h).1).map move ++ (route h).2

theorem head_spec (h : Head) : (headWord h).length ≤ 17 ∧
    key (run solved (headWord h)) = h.val := by
  constructor
  · have := (core_spec 9 (by decide) (route h).1).1
    have := (route_spec h).1
    simp only [headWord,List.length_append,List.length_map]
    omega
  · simpa only [headWord,run_append,start] using (route_spec h).2

def tailWord (c : Core 4) : List Move := (coreWord 4 (by decide) c).map bmove
def endpoint (h : Head) (c : Core 4) : State :=
  run (run solved (headWord h)) (tailWord c)

theorem tail_fixes (s : State) (c : Core 4) : agree keep (run s (tailWord c)) s := by
  have hf := b_fixed _ (core_spec 4 (by decide) c).2.2 s
  intro i hi
  rcases hi with hi | hi
  · exact hf.1 i hi
  · exact hf.2 i hi

theorem endpoint_key (h : Head) (c : Core 4) : key (endpoint h c) = h.val := by
  exact ((key_iff _ _).2 (tail_fixes _ c)).trans (head_spec h).2

theorem tail_action_inj : Function.Injective (fun c : Core 4 =>
    cWord (coreWord 4 (by decide) c)) := by
  intro a b h
  apply Subtype.ext
  apply Fto.Construct23.FingerprintOrdering.key_injective
  change Fto.Construct23.FingerprintFinite.key (Shell.perm a.val) =
    Fto.Construct23.FingerprintFinite.key (Shell.perm b.val)
  rw [← (core_spec 4 (by decide) a).2.1, ← (core_spec 4 (by decide) b).2.1]
  exact congrArg Fto.Construct23.FingerprintFinite.key h

theorem endpoint_injective : Function.Injective
    (fun z : Head × Core 4 => endpoint z.1 z.2) := by
  rintro ⟨h,c⟩ ⟨h',c'⟩ he
  have hh : h = h' := Subtype.ext
    ((endpoint_key h c).symm.trans ((congrArg key he).trans (endpoint_key h' c')))
  subst h'
  have hc : c = c' := Fto.Construct23.PhysicalTipPairs.right_bshifts_injective
    (run solved (headWord h)) (legal_run ⟨[],rfl⟩ _) _
    tail_action_inj he
  subst c'
  rfl

theorem endpoint_bound (h : Head) (c : Core 4) :
    legal (endpoint h c) ∧ within (endpoint h c) 21 := by
  have hc : (headWord h).length + (tailWord c).length ≤ 21 := by
    have := (head_spec h).1
    have ht := (core_spec 4 (by decide) c).1
    simp only [tailWord,List.length_map]
    omega
  let p := headWord h ++ tailWord c
  have he : endpoint h c = run solved p := by simp only [endpoint,p,run_append]
  rw [he]
  refine ⟨⟨p,rfl⟩, Fto.Construct23.ArrivalUnion.back p, ?_, ?_⟩
  · simpa only [Fto.Construct23.ArrivalUnion.back_length,p,List.length_append] using hc
  · rw [Fto.Construct23.ArrivalUnion.undo]
    exact Fto.Construct23.ArrivalUnion.solved_goal

/-- Any physical route with this schedule must pass the projected test.
    The converse needs a full-state tail match; a projected hit alone
    cannot certify the requested target. -/
theorem necessary (c : Core 9) (w : List Move) (hw : w.length ≤ 8) (d : Core 4) :
    key (run (run (start c) w) (tailWord d)) ∈ reach seeds 8 := by
  have he := (key_iff _ _).2 (tail_fixes (run (start c) w) d)
  rw [he]
  exact (head_reach _).2 ⟨c,w,hw,rfl⟩

private theorem sites_cover : ∀ j : Site, keep j ∨
    ∃ r : Fin 3, ∃ i : Tip, j = bTip r i := by decide +kernel

theorem endpoint_tip (h : Head) (c : Core 4) (r : Fin 3) (i : Tip) :
    endpoint h c (bTip r i) =
      run solved (headWord h) (bTip r (Shell.perm c.val i)) := by
  exact (WeakSliceCore.tips (coreWord 4 (by decide) c)
      (run solved (headWord h)) r i).trans
    (congrArg (fun f : Tip → Tip => run solved (headWord h) (bTip r (f i)))
      (core_spec 4 (by decide) c).2.1)

/-- An exact test for the chosen-head family. A projected hit determines
    one head, and only the labelled B-tip readings remain to be checked.
    The choice of one lift per key can omit other physical routes. -/
theorem recognize (t : State) :
    (∃ (h : Head) (c : Core 4), endpoint h c = t) ↔
      ∃ h : Head, h.val = key t ∧ ∃ c : Core 4,
        ∀ r i, run solved (headWord h) (bTip r (Shell.perm c.val i)) = t (bTip r i) := by
  constructor
  · rintro ⟨h,c,he⟩
    exact ⟨h,(endpoint_key h c).symm.trans (congrArg key he),c,
      fun r i => (endpoint_tip h c r i).symm.trans (congrFun he _)⟩
  · rintro ⟨h,hk,c,hc⟩
    refine ⟨h,c,funext ?_⟩
    intro j
    rcases sites_cover j with hj | ⟨r,i,rfl⟩
    · exact ((key_iff _ _).1 ((endpoint_key h c).trans hk)) j hj
    · exact (endpoint_tip h c r i).trans (hc r i)

theorem recognized_bound (t : State)
    (h : ∃ h : Head, h.val = key t ∧ ∃ c : Core 4,
      ∀ r i, run solved (headWord h) (bTip r (Shell.perm c.val i)) = t (bTip r i)) :
    legal t ∧ within t 21 := by
  obtain ⟨a,c,hc⟩ := (recognize t).2 h
  rw [← hc]
  exact endpoint_bound a c

/-- A producer may use any physical lift for each projected key. This
    interface permits a native breadth-first producer to supply its own
    predecessors instead of relying on the noncomputable choice above. -/
def LiftOK (l : Head → Core 9 × List Move) : Prop :=
  ∀ h, (l h).2.length ≤ 8 ∧ key (run (start (l h).1) (l h).2) = h.val

def liftedWord (l : Head → Core 9 × List Move) (h : Head) : List Move :=
  (coreWord 9 (by decide) (l h).1).map move ++ (l h).2

def lifted (l : Head → Core 9 × List Move) (h : Head) (c : Core 4) : State :=
  run (run solved (liftedWord l h)) (tailWord c)

theorem lifted_spec (l : Head → Core 9 × List Move) (hl : LiftOK l) (h : Head) :
    (liftedWord l h).length ≤ 17 ∧ key (run solved (liftedWord l h)) = h.val := by
  constructor
  · have := (core_spec 9 (by decide) (l h).1).1
    have := (hl h).1
    simp only [liftedWord,List.length_append,List.length_map]
    omega
  · simpa only [liftedWord,run_append,start] using (hl h).2

theorem lifted_key (l : Head → Core 9 × List Move) (hl : LiftOK l)
    (h : Head) (c : Core 4) : key (lifted l h c) = h.val :=
  ((key_iff _ _).2 (tail_fixes _ c)).trans (lifted_spec l hl h).2

theorem lifted_injective (l : Head → Core 9 × List Move) (hl : LiftOK l) :
    Function.Injective (fun z : Head × Core 4 => lifted l z.1 z.2) := by
  rintro ⟨h,c⟩ ⟨h',c'⟩ he
  have hh : h = h' := Subtype.ext
    ((lifted_key l hl h c).symm.trans ((congrArg key he).trans (lifted_key l hl h' c')))
  subst h'
  have hc : c = c' := Fto.Construct23.PhysicalTipPairs.right_bshifts_injective
    (run solved (liftedWord l h)) (legal_run ⟨[],rfl⟩ _) _ tail_action_inj he
  subst c'
  rfl

theorem lifted_bound (l : Head → Core 9 × List Move) (hl : LiftOK l)
    (h : Head) (c : Core 4) : legal (lifted l h c) ∧ within (lifted l h c) 21 := by
  let p := liftedWord l h ++ tailWord c
  have he : lifted l h c = run solved p := by simp only [lifted,p,run_append]
  have hc : p.length ≤ 21 := by
    have := (lifted_spec l hl h).1
    have := (core_spec 4 (by decide) c).1
    simp only [p,tailWord,List.length_append,List.length_map]
    omega
  rw [he]
  refine ⟨⟨p,rfl⟩, Fto.Construct23.ArrivalUnion.back p, ?_, ?_⟩
  · simpa only [Fto.Construct23.ArrivalUnion.back_length] using hc
  · rw [Fto.Construct23.ArrivalUnion.undo]
    exact Fto.Construct23.ArrivalUnion.solved_goal

#print axioms lifted_injective
#print axioms lifted_bound
#print axioms recognize
#print axioms lifted_injective
#print axioms lifted_bound
#print axioms recognized_bound
#print axioms head_reach
#print axioms endpoint_injective
#print axioms endpoint_bound
#print axioms necessary
end
#print axioms advance_key
#print axioms reach_iff
end Fto.Construct23.ProjectedHead21
