import PricedTritTail

/-! Eight alternating charged board runs: A(11), B/A/B/A/B/A(6),
    B(4). This is a physical generator, not a claim that its image
    contains every named slice. -/
namespace Fto.Construct23.EightRunPriced
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.WeakSliceCore Fto.Construct23.InterleavedProduct
open Fto.Construct23.IndependentPricedRuns (a_fixed edge_stable centre_stable)

set_option maxHeartbeats 2000000

def zig (a : Fin 6 → Shift) : List Move :=
  [bmove (a 0), move (a 1), bmove (a 2), move (a 3), bmove (a 4), move (a 5)]

def aSig (w : List Shift) : State :=
  fun i => if Projection.centre true i then run solved (w.map move) i else 0

def eSig (w : List Move) : State :=
  fun i => if Projection.edge i then run solved w i else 0

def Head := {s : State // ∃ w : List Shift, w.length = 11 ∧ eWord w = 0 ∧ aSig w = s}
def Middle := {s : State // ∃ a : Fin 6 → Shift, eSig (zig a) = s}
def Tail (e : Edge) :=
  {f : Tip → Tip // ∃ w : List Shift, w.length = 4 ∧ eWord w = e ∧ cWord w = f}

noncomputable def aw (x : Head) := Classical.choose x.property
theorem aw_spec (x : Head) : (aw x).length = 11 ∧ eWord (aw x) = 0 ∧ aSig (aw x) = x.val :=
  Classical.choose_spec x.property
noncomputable def mw (q : Middle) := Classical.choose q.property
theorem mw_spec (q : Middle) : eSig (zig (mw q)) = q.val :=
  Classical.choose_spec q.property
noncomputable def bw {e : Edge} (c : Tail e) := Classical.choose c.property
theorem bw_spec {e : Edge} (c : Tail e) :
    (bw c).length = 4 ∧ eWord (bw c) = e ∧ cWord (bw c) = c.val :=
  Classical.choose_spec c.property

noncomputable def u (x : Head) := (aw x).map move
noncomputable def v (q : Middle) := zig (mw q)
noncomputable def w {e : Edge} (c : Tail e) := (bw c).map bmove

theorem head_sep (x y : Head)
    (h : agree (Projection.centre true) (run solved (u x)) (run solved (u y))) : x = y := by
  apply Subtype.ext
  rw [← (aw_spec x).2.2, ← (aw_spec y).2.2]
  funext i
  by_cases hi : Projection.centre true i
  · simpa only [aSig, if_pos hi, u] using h i hi
  · simp only [aSig, if_neg hi]

theorem middle_sep (x y : Middle)
    (h : agree Projection.edge (run solved (v x)) (run solved (v y))) : x = y := by
  apply Subtype.ext
  rw [← mw_spec x, ← mw_spec y]
  funext i
  by_cases hi : Projection.edge i
  · simpa only [eSig, if_pos hi, v] using h i hi
  · simp only [eSig, if_neg hi]

theorem tail_sep (e : Edge) : Function.Injective (fun c : Tail e => cWord (bw c)) := by
  intro a b h
  apply Subtype.ext
  exact (bw_spec a).2.2.symm.trans (h.trans (bw_spec b).2.2)

theorem injective (e : Edge) : Function.Injective (fun z : (Middle × Head) × Tail e =>
    emit solved u v w z.1.1 z.1.2 z.2) := by
  rintro ⟨⟨q,x⟩,c⟩ ⟨⟨q',x'⟩,c'⟩ eq
  have hab : eWord (bw c) = eWord (bw c') := (bw_spec c).2.1.trans (bw_spec c').2.1.symm
  have hp (s) := Fto.Construct23.PricedTritTail.projections (bw c) (bw c') hab s
  have heq : run (run (run solved (u x)) (v q)) ((bw c).map bmove) =
      run (run (run solved (u x')) (v q')) ((bw c').map bmove) := eq
  have pe : agree Projection.edge (run (run solved (u x)) (v q))
      (run (run solved (u x')) (v q')) := by
    apply (Fto.Construct23.PricedTritTail.cancel_projection edge_stable
      (bw c) (bw c') (fun s => (hp s).1) _ _).1
    exact fun i _ => congrFun heq i
  have hx0 (x : Head) : agree Projection.edge (run solved (u x)) solved :=
    a_fixed _ (aw_spec x).2.1 _
  have hq : q = q' := middle_sep _ _ (agree_trans
    (agree_symm (agree_run edge_stable (hx0 x) (v q)))
    (agree_trans pe (agree_run edge_stable (hx0 x') (v q'))))
  subst q'
  have pd : agree (Projection.centre true) (run (run solved (u x)) (v q))
      (run (run solved (u x')) (v q)) := by
    apply (Fto.Construct23.PricedTritTail.cancel_projection centre_stable
      (bw c) (bw c') (fun s => (hp s).2) _ _).1
    exact fun i _ => congrFun heq i
  have hx := head_sep _ _ ((agree_run_iff centre_stable _ _ (v q)).1 pd)
  subst x'
  have hc : c = c' := Fto.Construct23.PhysicalTipPairs.right_bshifts_injective _
    (legal_run (legal_run (show legal solved from ⟨[],rfl⟩) (u x)) (v q))
    (@bw e) (tail_sep e) heq
  subst c'
  rfl

theorem priced_bound (e : Edge) (q : Middle) (x : Head) (c : Tail e) :
    legal (emit solved u v w q x c) ∧ within (emit solved u v w q x c) 21 := by
  have hu : (u x).length = 11 := by simpa only [u,List.length_map] using (aw_spec x).1
  have hv : (v q).length = 6 := by simp only [v,zig,List.length_cons,List.length_nil]
  have hw : (w c).length = 4 := by simpa only [w,List.length_map] using (bw_spec c).1
  have hf : ElevenBlocks.frame 0 = solved := by
    funext i
    exact (by decide +kernel : ∀ j, ElevenBlocks.frame 0 j = solved j) i
  simpa only [hf] using InterleavedProduct.solved 0 u v (@w e) q x c 21 (by omega)

/-- Every emitted certificate has the stated board schedule, with
    nonempty segments and exact charged length. -/
theorem schedule (e : Edge) (q : Middle) (x : Head) (c : Tail e) :
    (u x).length = 11 ∧ v q = zig (mw q) ∧ (v q).length = 6 ∧ (w c).length = 4 ∧
    emit solved u v w q x c = run solved (u x ++ v q ++ w c) := by
  refine ⟨?_,rfl,?_,?_,?_⟩
  · simpa only [u,List.length_map] using (aw_spec x).1
  · simp only [v,zig,List.length_cons,List.length_nil]
  · simpa only [w,List.length_map] using (bw_spec c).1
  · simp only [emit,run_append]

private theorem move_not_b : ∀ k : Shift, ¬ onB (move k) := by decide +kernel

noncomputable def blocks (e : Edge) (q : Middle) (x : Head) (c : Tail e) : List (Bool × List Move) :=
  let a := mw q
  [(false,u x), (true,[bmove (a 0)]), (false,[move (a 1)]),
   (true,[bmove (a 2)]), (false,[move (a 3)]), (true,[bmove (a 4)]),
   (false,[move (a 5)]), (true,w c)]

/-- The actual replay has eight nonempty, alternating board runs.
    The 21 charge is for the displayed word, without cancellation.
    It is not a lower bound on the shortest route to its endpoint. -/
theorem eight_blocks (e : Edge) (q : Middle) (x : Head) (c : Tail e) :
    (blocks e q x c).map Prod.fst = [false,true,false,true,false,true,false,true] ∧
    (∀ b ∈ blocks e q x c, b.2 ≠ [] ∧ ∀ m ∈ b.2, onB m ↔ b.1 = true) ∧
    emit solved u v w q x c = run solved ((blocks e q x c).flatMap Prod.snd) := by
  have hu : u x ≠ [] := by
    have h : (u x).length = 11 := by simpa only [u,List.length_map] using (aw_spec x).1
    intro z
    simp only [z,List.length_nil] at h
    omega
  have hw : w c ≠ [] := by
    have h : (w c).length = 4 := by simpa only [w,List.length_map] using (bw_spec c).1
    intro z
    simp only [z,List.length_nil] at h
    omega
  have ua : ∀ m ∈ u x, ¬ onB m := by
    intro m hm
    obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
    exact move_not_b k
  have wb : ∀ m ∈ w c, onB m := by
    intro m hm
    obtain ⟨k,_,rfl⟩ := List.mem_map.mp hm
    exact bmove_onB k
  refine ⟨rfl, ?_, ?_⟩
  · intro b hb
    simp only [blocks,List.mem_cons,List.not_mem_nil,or_false] at hb
    rcases hb with h|h|h|h|h|h|h|h <;> subst b
    · exact ⟨hu,fun m hm => by simp only [Bool.false_eq_true, iff_false]; exact ua m hm⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [bmove_onB]⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [move_not_b]⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [bmove_onB]⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [move_not_b]⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [bmove_onB]⟩
    · exact ⟨by simp,fun m hm => by simp only [List.mem_singleton] at hm; subst m; simp [move_not_b]⟩
    · exact ⟨hw,fun m hm => by simp only [iff_true]; exact wb m hm⟩
  · simp only [blocks,List.flatMap_cons,List.flatMap_nil,List.append_nil,
      List.cons_append,List.nil_append,emit,v,zig,run_append]
    rfl

theorem block_prices (e : Edge) (q : Middle) (x : Head) (c : Tail e) :
    (blocks e q x c).map (fun b => b.2.length) = [11,1,1,1,1,1,1,4] := by
  have hu : (u x).length = 11 := by simpa only [u,List.length_map] using (aw_spec x).1
  have hw : (w c).length = 4 := by simpa only [w,List.length_map] using (bw_spec c).1
  simp only [blocks,List.map_cons,List.map_nil,List.length_cons,List.length_nil,hu,hw]

/-- Explicit nonempty control with a nonzero final trit. -/
def headControlWord : List Shift := [0,1,2,3,0,5,6,7,0,1,5]
def tailControlWord : List Shift := [0,1,2,3]
def controlHead : Head :=
  ⟨aSig headControlWord, headControlWord, by decide, by decide +kernel, rfl⟩
def controlMiddle : Middle := ⟨eSig (zig (fun _ => 0)), (fun _ => 0), rfl⟩
def controlTail : Tail (eWord tailControlWord) :=
  ⟨cWord tailControlWord,tailControlWord,by decide, rfl,rfl⟩

theorem control_trit : eWord tailControlWord ≠ 0 := by decide +kernel

theorem realized :
    ∃ s : State, legal s ∧ within s 21 ∧
      ∃ bs : List (Bool × List Move),
        bs.map Prod.fst = [false,true,false,true,false,true,false,true] ∧
        bs.map (fun b => b.2.length) = [11,1,1,1,1,1,1,4] ∧
        (∀ b ∈ bs, b.2 ≠ [] ∧ ∀ m ∈ b.2, onB m ↔ b.1 = true) ∧
        s = run solved (bs.flatMap Prod.snd) := by
  let e := eWord tailControlWord
  let q := controlMiddle
  let x := controlHead
  let c := controlTail
  have h := eight_blocks e q x c
  obtain ⟨hl,hb⟩ := priced_bound e q x c
  exact ⟨_,hl,hb,blocks e q x c,h.1,block_prices _ _ _ _,h.2.1,h.2.2⟩

private theorem sites_cover : ∀ j : Site, Projection.edge j ∨
    Projection.centre true j ∨ ∃ r : Fin 3, ∃ i : Tip, j = bTip r i := by
  decide +kernel

private theorem pull_agree {D : Site → Prop} (hd : stable D)
    (s t : State) (v : List Move) :
    agree D (run s v) t ↔ agree D s (run t (Fto.Construct23.ArrivalUnion.back v)) := by
  constructor
  · intro h
    have hh := agree_run hd h (Fto.Construct23.ArrivalUnion.back v)
    rwa [Fto.Construct23.ArrivalUnion.undo] at hh
  · intro h
    have hh := agree_run hd h v
    rwa [Fto.Construct23.ArrivalUnion.undo_right] at hh

/-- Exact target-side test for this fixed-trit generator. The reference
    word only normalizes coordinates and contributes no charged moves.
    The tip test uses the actual labelled action, not a colour-free proxy. -/
theorem target_match (e : Edge) (ref : List Shift) (hr : eWord ref = e)
    (t : State) (q : Middle) (x : Head) (c : Tail e) :
    emit solved u v w q x c = t ↔
      agree Projection.edge (run solved (v q))
        (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove))) ∧
      agree (Projection.centre true) (run solved (u x))
        (run (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove)))
          (Fto.Construct23.ArrivalUnion.back (v q))) ∧
      (∀ r i, run (run solved (u x)) (v q) (bTip r (c.val i)) = t (bTip r i)) := by
  let s := run (run solved (u x)) (v q)
  let t' := run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove))
  have hp := Fto.Construct23.PricedTritTail.projections (bw c) ref ((bw_spec c).2.1.trans hr.symm) s
  have ht (r : Fin 3) (i : Tip) :
      run s (w c) (bTip r i) = s (bTip r (c.val i)) := by
    exact (WeakSliceCore.tips (bw c) s r i).trans
      (congrArg (fun f : Tip → Tip => s (bTip r (f i))) (bw_spec c).2.2)
  have htail : run s (w c) = t ↔
      agree Projection.edge (run s (ref.map bmove)) t ∧
      agree (Projection.centre true) (run s (ref.map bmove)) t ∧
      (∀ r i, s (bTip r (c.val i)) = t (bTip r i)) := by
    constructor
    · intro h
      exact ⟨fun j hj => (hp.1 j hj).symm.trans (congrFun h j),
        fun j hj => (hp.2 j hj).symm.trans (congrFun h j),
        fun r i => (ht r i).symm.trans (congrFun h _)⟩
    · rintro ⟨he,hc,ht'⟩
      funext j
      rcases sites_cover j with hj | hj | ⟨r,i,rfl⟩
      · exact (hp.1 j hj).trans (he j hj)
      · exact (hp.2 j hj).trans (hc j hj)
      · exact (ht r i).trans (ht' r i)
  change run s (w c) = t ↔ _
  rw [htail, pull_agree edge_stable, pull_agree centre_stable]
  have ha := agree_run edge_stable (a_fixed _ (aw_spec x).2.1 solved) (v q)
  have he : agree Projection.edge s t' ↔ agree Projection.edge (run solved (v q)) t' :=
    ⟨fun h => agree_trans (agree_symm ha) h, fun h => agree_trans ha h⟩
  rw [he, pull_agree centre_stable]

theorem target_heads_unique (ref : List Shift) (t : State)
    (q q' : Middle) (x x' : Head)
    (hq : agree Projection.edge (run solved (v q))
      (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove))))
    (hq' : agree Projection.edge (run solved (v q'))
      (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove))))
    (hx : agree (Projection.centre true) (run solved (u x))
      (run (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove)))
        (Fto.Construct23.ArrivalUnion.back (v q))))
    (hx' : agree (Projection.centre true) (run solved (u x'))
      (run (run t (Fto.Construct23.ArrivalUnion.back (ref.map bmove)))
        (Fto.Construct23.ArrivalUnion.back (v q')))) : q = q' ∧ x = x' := by
  have h := middle_sep _ _ (agree_trans hq (agree_symm hq'))
  subst q'
  exact ⟨rfl,head_sep _ _ (agree_trans hx (agree_symm hx'))⟩

#print axioms target_match
#print axioms target_heads_unique
#print axioms realized
#print axioms block_prices
#print axioms eight_blocks
#print axioms injective
#print axioms priced_bound
#print axioms schedule
end Fto.Construct23.EightRunPriced
