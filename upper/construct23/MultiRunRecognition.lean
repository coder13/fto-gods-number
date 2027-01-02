import AlternatingRecognition

/-! Exact physical recognition for any specified sequence of board runs.
    The budget is allocated per run, and unused turns are permitted. -/
namespace Fto.Construct23.MultiRunRecognition
open Fto Fto.Algebra Fto.Construct23.AlternatingRecognition
open Fto.Construct23.BOrbitForest Fto.Construct23.CheckerSideSwap
open Fto.Construct23.FullBPhysical Fto.Construct23.ArrivalUnion
noncomputable section

def onSide (b : Bool) (m : Move) : Prop := if b then onB m else onA m

def atSide (b : Bool) (s : State) (z : Key) : State :=
  if b then atKey s z else atA s z

theorem side_keys {s t : State} (hs : legal s) (b : Bool) (d : Nat) :
    (∃ w : List Move, (∀ m ∈ w, onSide b m) ∧ w.length ≤ d ∧ run s w = t) ↔
    ∃ z : Key, shortKey d z ∧ atSide b s z = t := by
  cases b with
  | false => exact radiusA_keys s t d
  | true => exact radius_keys hs d

def words : List Bool → State → State → Nat → Prop
  | [], s, t, _ => s = t
  | b :: bs, s, t, k => ∃ (w : List Move) (d n : Nat),
      (∀ m ∈ w, onSide b m) ∧ w.length ≤ d ∧ d+n ≤ k ∧ words bs (run s w) t n

def keys : List Bool → State → State → Nat → Prop
  | [], s, t, _ => s = t
  | b :: bs, s, t, k => ∃ (z : Key) (d n : Nat),
      shortKey d z ∧ d+n ≤ k ∧ keys bs (atSide b s z) t n

private theorem side_legal {s : State} (hs : legal s) (b : Bool) (z : Key) :
    legal (atSide b s z) := by
  cases b with
  | false => exact legal_run hs _
  | true => exact legal_run hs _

/-- All joins compare complete physical states. This equivalence holds for
    any finite schedule, including repeated boards and empty runs. -/
theorem keys_iff (bs : List Bool) {s t : State} (hs : legal s) (k : Nat) :
    keys bs s t k ↔ words bs s t k := by
  induction bs generalizing s k with
  | nil => rfl
  | cons b bs ih =>
    constructor
    · rintro ⟨z,d,n,hz,hk,ht⟩
      obtain ⟨w,hw,hd,he⟩ := (side_keys hs b d).2 ⟨z,hz,rfl⟩
      refine ⟨w,d,n,hw,hd,hk,?_⟩
      rw [he]
      exact (ih (side_legal hs b z) n).1 ht
    · rintro ⟨w,d,n,hw,hd,hk,ht⟩
      obtain ⟨z,hz,he⟩ := (side_keys hs b d).1 ⟨w,hw,hd,rfl⟩
      refine ⟨z,d,n,hz,hk,?_⟩
      rw [he]
      exact (ih (legal_run hs w) n).2 ht

theorem words_path (bs : List Bool) {s t : State} {k : Nat}
    (h : words bs s t k) : ∃ w : List Move, w.length ≤ k ∧ run s w = t := by
  induction bs generalizing s k with
  | nil => exact ⟨[],by simp,h⟩
  | cons b bs ih =>
    obtain ⟨w,d,n,_,hd,hk,ht⟩ := h
    obtain ⟨v,hv,he⟩ := ih ht
    refine ⟨w ++ v,?_,?_⟩
    · rw [List.length_append]
      omega
    · rw [run_append,he]

theorem aba_words {s t : State} {k : Nat} (h : routeABA s t k) :
    words [false,true,false] s t k := by
  obtain ⟨u,v,w,hu,hv,hw,hk,he⟩ := h
  refine ⟨u,u.length,v.length+w.length,hu,Nat.le_refl _,by omega,?_⟩
  refine ⟨v,v.length,w.length,hv,Nat.le_refl _,Nat.le_refl _,?_⟩
  refine ⟨w,w.length,0,hw,Nat.le_refl _,by omega,?_⟩
  exact he

theorem aba_keys {s t : State} (hs : legal s) {k : Nat} (h : routeABA s t k) :
    keys [false,true,false] s t k :=
  (keys_iff _ hs k).2 (aba_words h)

/-- A checked key route is a constructive upper-bound certificate. -/
theorem keys_bound (bs : List Bool) {s t : State} (hs : legal s) {k n : Nat}
    (h : keys bs s t k) (hn : within s n) : within t (n+k) := by
  obtain ⟨w,hw,he⟩ := words_path bs ((keys_iff bs hs k).1 h)
  obtain ⟨v,hv,hg⟩ := hn
  refine ⟨back w ++ v,?_,?_⟩
  · rw [List.length_append,back_length]
    omega
  · rw [← he,run_append,ArrivalUnion.undo]
    exact hg

#print axioms keys_iff
#print axioms keys_bound
#print axioms aba_keys
end
end Fto.Construct23.MultiRunRecognition
