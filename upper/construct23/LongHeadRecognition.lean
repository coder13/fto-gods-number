import LongHeadShortTail

/-! Exact physical recognition of the long-head/short-tail family. -/
set_option maxHeartbeats 1600000
namespace Fto.Construct23.LongHeadRecognition
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.InterleavedProduct Fto.Construct23.WeakSliceCore
open Fto.Construct23.LongHeadShortTail

private theorem sites_cover : ∀ j : Site, Projection.edge j ∨
    Projection.centre true j ∨ ∃ r : Fin 3, ∃ i : Tip, j = bTip r i := by
  decide +kernel

/-- A short B core fixes edges and the selected centre side. All remaining
    sites are read through the B corner/centre triples. -/
theorem tail_match (s t : State) (c : Fto.Construct23.LongHeadShortTail.Short) :
    run s (w c) = t ↔
      agree Projection.edge s t ∧ agree (Projection.centre true) s t ∧
      (∀ r i, s (bTip r (Shell.perm c.val i)) = t (bTip r i)) := by
  have hf := Fto.Construct23.IndependentPricedRuns.b_fixed (word c) (word_spec c).2.2 s
  have ht (r : Fin 3) (i : Tip) :
      run s (w c) (bTip r i) = s (bTip r (Shell.perm c.val i)) := by
    exact (WeakSliceCore.tips (word c) s r i).trans
      (congrArg (fun f : Tip → Tip => s (bTip r (f i))) (word_spec c).2.1)
  constructor
  · intro h
    exact ⟨fun j hj => (hf.1 j hj).symm.trans (congrFun h j),
      fun j hj => (hf.2 j hj).symm.trans (congrFun h j),
      fun r i => (ht r i).symm.trans (congrFun h _)⟩
  · rintro ⟨he,hd,hc⟩
    funext j
    rcases sites_cover j with hj | hj | ⟨r,i,rfl⟩
    · exact (hf.1 j hj).trans (he j hj)
    · exact (hf.2 j hj).trans (hd j hj)
    · exact (ht r i).trans (hc r i)

/-- Check the complete physical endpoint using its edge reading, its
    centre reading and the short B core's paired-tip reading. -/
theorem match_iff (t : State) (q : Middle) (x : Left) (c : Fto.Construct23.LongHeadShortTail.Short) :
    emit solved u v w q x c = t ↔
      agree Projection.edge (run solved (v q)) t ∧
      agree (Projection.centre true) (run (run solved (u x)) (v q)) t ∧
      (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) =
        t (bTip r i)) := by
  have hu := Fto.Construct23.IndependentPricedRuns.a_fixed (word (cr x)) (word_spec (cr x)).2.2 solved
  have he := agree_run Fto.Construct23.IndependentPricedRuns.edge_stable hu (v q)
  change run (run (run solved (u x)) (v q)) (w c) = t ↔ _
  rw [tail_match]
  constructor
  · rintro ⟨h,d,k⟩
    exact ⟨agree_trans (agree_symm he) h,d,k⟩
  · rintro ⟨h,d,k⟩
    exact ⟨agree_trans he h,d,k⟩

/-- The two cheap projected tests are necessary for any member.
    The remaining test checks every labelled B-tip site. -/
theorem recognized_iff (t : State) :
    (∃ q x c, emit solved u v w q x c = t) ↔
      ∃ (q : Middle) (x : Left) (c : Fto.Construct23.LongHeadShortTail.Short),
        agree Projection.edge (run solved (v q)) t ∧
        agree (Projection.centre true) (run (run solved (u x)) (v q)) t ∧
        (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) =
          t (bTip r i)) := by
  constructor
  · rintro ⟨q,x,c,h⟩
    exact ⟨q,x,c,(match_iff t q x c).1 h⟩
  · rintro ⟨q,x,c,h⟩
    exact ⟨q,x,c,(match_iff t q x c).2 h⟩

theorem recognized_bound (t : State)
    (h : ∃ (q : Middle) (x : Left) (c : Fto.Construct23.LongHeadShortTail.Short),
        agree Projection.edge (run solved (v q)) t ∧
        agree (Projection.centre true) (run (run solved (u x)) (v q)) t ∧
        (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) =
          t (bTip r i))) : legal t ∧ within t 23 := by
  obtain ⟨q,x,c,hc⟩ := (recognized_iff t).2 h
  rw [← hc]
  exact family_cost q x c

/-- Masking retains physical colour names, including repeated colours. -/
def edgeKey (s : State) : State := fun i => if Projection.edge i then s i else 0
def centreKey (s : State) : State := fun i => if Projection.centre true i then s i else 0

private theorem key_eq_iff (D : Site → Prop) [DecidablePred D] (s t : State) :
    (fun i => if D i then s i else 0) = (fun i => if D i then t i else 0) ↔
      agree D s t := by
  constructor
  · intro h i hi
    simpa only [if_pos hi] using congrFun h i
  · intro h
    funext i
    by_cases hi : D i
    · simpa only [if_pos hi] using h i hi
    · simp only [if_neg hi]

private theorem agree_undo {D : Site → Prop} (hd : stable D)
    (s t : State) (v : List Move) :
    agree D (run s v) t ↔ agree D s (run t (Fto.Construct23.ArrivalUnion.back v)) := by
  constructor
  · intro h
    have hh := agree_run hd h (Fto.Construct23.ArrivalUnion.back v)
    rwa [Fto.Construct23.ArrivalUnion.undo] at hh
  · intro h
    have hh := agree_run hd h v
    rwa [Fto.Construct23.ArrivalUnion.undo_right] at hh

theorem middle_key (q : Middle) : edgeKey (run solved (v q)) = q.val :=
  (mr_spec q).2

theorem left_key (x : Left) : centreKey (run solved (u x)) = x.val :=
  cr_spec x

/-- Recover the two head parameters by lookup in their respective
    projected catalogues. The second lookup is in the inverse middle frame.
    The remaining labelled-tip test is still required. -/
theorem normalized_match (t : State) (q : Middle) (x : Left)
    (c : Fto.Construct23.LongHeadShortTail.Short) :
    emit solved u v w q x c = t ↔
      q.val = edgeKey t ∧
      x.val = centreKey (run t (Fto.Construct23.ArrivalUnion.back (v q))) ∧
      (∀ r i, run (run solved (u x)) (v q) (bTip r (Shell.perm c.val i)) =
        t (bTip r i)) := by
  rw [match_iff]
  have he : agree Projection.edge (run solved (v q)) t ↔ q.val = edgeKey t := by
    rw [← middle_key q]
    exact (key_eq_iff _ _ _).symm
  have hc : agree (Projection.centre true) (run (run solved (u x)) (v q)) t ↔
      x.val = centreKey (run t (Fto.Construct23.ArrivalUnion.back (v q))) := by
    rw [agree_undo Fto.Construct23.IndependentPricedRuns.centre_stable, ← left_key x]
    exact (key_eq_iff _ _ _).symm
  rw [he, hc]

/-- There is at most one middle and one left key passing the two
    projected tests, even when colours repeat. -/
theorem head_keys_unique (t : State) (q q' : Middle) (x x' : Left)
    (hq : q.val = edgeKey t) (hq' : q'.val = edgeKey t)
    (hx : x.val = centreKey (run t (Fto.Construct23.ArrivalUnion.back (v q))))
    (hx' : x'.val = centreKey (run t (Fto.Construct23.ArrivalUnion.back (v q')))) :
    q = q' ∧ x = x' := by
  have h : q = q' := Subtype.ext (hq.trans hq'.symm)
  subst q'
  exact ⟨rfl,Subtype.ext (hx.trans hx'.symm)⟩

#print axioms normalized_match
#print axioms head_keys_unique
#print axioms tail_match
#print axioms match_iff
#print axioms recognized_bound
end Fto.Construct23.LongHeadRecognition
