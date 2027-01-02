import MultiRunRecognition

/-! Charged joins of independently recognized board runs. -/
namespace Fto.Construct23.MultiRunMeet
open Fto Fto.Construct23.MultiRunRecognition
open Fto.Algebra Fto.Construct23.AlternatingRecognition
open Fto.Construct23.CheckerSideSwap Fto.Construct23.ArrivalUnion

theorem keys_mono (bs : List Bool) {s t : State} {k l : Nat}
    (h : keys bs s t k) (hkl : k ≤ l) : keys bs s t l := by
  cases bs with
  | nil => exact h
  | cons b bs =>
    obtain ⟨z,d,n,hz,hk,ht⟩ := h
    exact ⟨z,d,n,hz,by omega,ht⟩

/-- Split at a run boundary. The joining state is shared in the physical
    frame and both prices are charged to the same budget. -/
theorem keys_append (xs ys : List Bool) (s t : State) (k : Nat) :
    keys (xs ++ ys) s t k ↔ ∃ (u : State) (a b : Nat),
      a+b ≤ k ∧ keys xs s u a ∧ keys ys u t b := by
  induction xs generalizing s k with
  | nil =>
    constructor
    · intro h
      exact ⟨s,0,k,by omega,rfl,h⟩
    · rintro ⟨u,a,b,hk,he,ht⟩
      change s = u at he
      subst u
      exact keys_mono ys ht (by omega)
  | cons c xs ih =>
    constructor
    · rintro ⟨z,d,n,hz,hk,ht⟩
      obtain ⟨u,a,b,hab,ha,hb⟩ := (ih (atSide c s z) n).1 ht
      exact ⟨u,d+a,b,by omega,⟨z,d,a,hz,by omega,ha⟩,hb⟩
    · rintro ⟨u,a,b,hk,ha,hb⟩
      obtain ⟨z,d,n,hz,hd,ht⟩ := ha
      exact ⟨z,d,n+b,hz,by omega,
        (ih (atSide c s z) (n+b)).2 ⟨u,n,b,by omega,ht,hb⟩⟩

private theorem inverse_side (b : Bool) (m : Move) (h : onSide b m) :
    onSide b (inverse m) := by
  cases b with
  | false =>
    obtain ⟨i,hi⟩ := h
    have hi' : ∀ i : Shift, ∃ j : Shift, move j = inverse (move i) :=
      by decide +kernel
    obtain ⟨j,hj⟩ := hi' i
    exact ⟨j,by rw [← hi]; exact hj⟩
  | true =>
    obtain ⟨i,hi⟩ := bmove_surj m h
    have hi' : ∀ i : Shift, ∃ j : Shift, bmove j = inverse (bmove i) :=
      by decide +kernel
    obtain ⟨j,hj⟩ := hi' i
    exact hj ▸ (bmove_onB j) |> fun h => by
      rw [hi] at h
      exact h

private theorem back_side (b : Bool) (w : List Move) (hw : ∀ m ∈ w, onSide b m) :
    ∀ m ∈ ArrivalUnion.back w, onSide b m := by
  induction w with
  | nil => simp [ArrivalUnion.back]
  | cons x xs ih =>
    intro m hm
    change m ∈ ArrivalUnion.back xs ++ [inverse x] at hm
    rcases List.mem_append.mp hm with hm | hm
    · exact ih (fun j hj => hw j (by simp [hj])) m hm
    · have he := List.mem_singleton.mp hm
      subst m
      exact inverse_side b x (hw x (by simp))

private theorem keys_legal (bs : List Bool) {s t : State} (hs : legal s)
    {k : Nat} (h : keys bs s t k) : legal t := by
  obtain ⟨w,_,he⟩ := words_path bs ((keys_iff bs hs k).1 h)
  rw [← he]
  exact legal_run hs w

/-- Reverse a priced schedule from its physical endpoint. No frame or
    stabilizer quotient is taken at the join. -/
theorem keys_reverse (bs : List Bool) {s t : State} (hs : legal s) {k : Nat}
    (h : keys bs s t k) : keys bs.reverse t s k := by
  induction bs generalizing s k with
  | nil => exact h.symm
  | cons b bs ih =>
    obtain ⟨z,d,n,hz,hk,ht⟩ := h
    have hu : legal (atSide b s z) := by
      cases b with
      | false => exact legal_run hs _
      | true => exact legal_run hs _
    obtain ⟨w,hw,hd,he⟩ := (side_keys hs b d).2 ⟨z,hz,rfl⟩
    have hr : keys [b] (atSide b s z) s d := by
      apply (keys_iff [b] hu d).2
      refine ⟨ArrivalUnion.back w,d,0,back_side b w hw,?_,by omega,?_⟩
      · rw [ArrivalUnion.back_length]; exact hd
      · change run (atSide b s z) (ArrivalUnion.back w) = s
        rw [← he,ArrivalUnion.undo]
    have hi := ih hu ht
    have hj := (keys_append bs.reverse [b] t s (n+d)).2
      ⟨atSide b s z,n,d,by omega,hi,hr⟩
    simpa using keys_mono _ hj (show n+d ≤ k by omega)

/-- Independent searches from both endpoints suffice exactly when their
    complete physical states coincide within the combined charge. -/
theorem meet_iff (xs ys : List Bool) {s t : State} (hs : legal s) (ht : legal t)
    (k : Nat) : keys (xs ++ ys) s t k ↔ ∃ (u : State) (a b : Nat),
      a+b ≤ k ∧ keys xs s u a ∧ keys ys.reverse t u b := by
  constructor
  · intro h
    obtain ⟨u,a,b,hab,ha,hb⟩ := (keys_append xs ys s t k).1 h
    exact ⟨u,a,b,hab,ha,keys_reverse ys (keys_legal xs hs ha) hb⟩
  · rintro ⟨u,a,b,hab,ha,hb⟩
    have hr := keys_reverse ys.reverse ht hb
    rw [List.reverse_reverse] at hr
    exact (keys_append xs ys s t k).2 ⟨u,a,b,hab,ha,hr⟩

#print axioms meet_iff
end Fto.Construct23.MultiRunMeet
