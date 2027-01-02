import Fto.Lower.TwistCycle

/-! The middle-turn orientation from lower/h200/twist_middle.cpp.
For a directed turn, carry it to turn zero and normalize the first
stationary edge label to 24. Compare the minimum nine-nibble codes
for both directions. Ties are accepted in both directions.

Here we quantify over generator words, so the proof needs neither a
choice of transporter nor a trusted enumeration of the group. -/
namespace Fto.Lower.TwistKey
open Orbit Twist
set_option maxHeartbeats 20000000
set_option exponentiation.threshold 512

def still : List Site := [24,26,28,29,30,31,32,33,34]

/-- All non-edge labels are treated alike, including out-of-range labels.
This makes the two orientation theorems valid on arbitrary State functions. -/
private def edge (v : Nat) := if 24 ≤ v ∧ v < 36 then v else 0

def code (x : State) : Nat :=
  still.foldl (fun a i => 16*a + (edge (x i) - 24)) 0

def Scores (x : State) (m : Move) (z : Nat) :=
  ∃ gs, turn gs m = 0 ∧ edge (transform gs x 24) = 24 ∧ code (transform gs x) = z

/-- Comparing minima without assigning a numerical sentinel to the empty set. -/
def keep (x : State) (m : Move) :=
  ∀ z, Scores x (inverse m) z → ∃ t, Scores x m t ∧ t ≤ z

private theorem project (k : Generator) (v : Nat) :
    edge (col k (edge v)) = edge (col k v) := by
  by_cases h : v < 60
  · exact (by decide +kernel : ∀ k (i : Site),
      edge (col k (edge i.val)) = edge (col k i.val)) k ⟨v,h⟩
  · have bound : colorMap k.val < 2^(8*v) :=
      Nat.lt_of_lt_of_le ((by decide +kernel : ∀ k : Generator, colorMap k.val < 2^(8*60)) k)
        (Nat.pow_le_pow_right (by decide) (by omega))
    have zero : col k v = 0 := by simp [col,Nat.shiftRight_eq_div_pow,Nat.div_eq_of_lt bound]
    rw [show edge v = 0 from ite_eq_right (by omega),zero]
    exact (by decide +kernel : ∀ k, edge (col k 0) = edge 0) k

private def Agree (x y : State) := ∀ i, edge (x i) = edge (y i)

private theorem agree_act {x y : State} (h : Agree x y) (k : Generator) :
    Agree (act k x) (act k y) := by
  intro i
  unfold act
  rw [← project k (x _),← project k (y _), h]

private theorem agree_transform {x y : State} (h : Agree x y) (gs : List Generator) :
    Agree (transform gs x) (transform gs y) := by
  induction gs generalizing x y with
  | nil => exact h
  | cons k gs ih => exact ih (agree_act h k)

private theorem code_congr {x y : State} (h : ∀ i ∈ still, edge (x i) = edge (y i)) :
    code x = code y := by
  unfold code
  suffices ∀ (l : List Site) (a : Nat), (∀ i ∈ l, edge (x i) = edge (y i)) →
      l.foldl (fun a i => 16*a + (edge (x i) - 24)) a =
        l.foldl (fun a i => 16*a + (edge (y i) - 24)) a from this still 0 h
  intro l
  induction l with
  | nil => exact fun _ _ => rfl
  | cons i l ih =>
    intro a he
    rw [List.foldl_cons,List.foldl_cons,he i (by simp)]
    exact ih _ (fun j hj => he j (List.mem_cons_of_mem _ hj))

private def back (k : Generator) : List Generator :=
  if k == 0 || k == 2 then [k,k] else [k]

private theorem undo_act (k : Generator) (x : State) : Agree (transform (back k) (act k x)) x := by
  let y := fun i => edge (x i)
  have same : Agree x y := by intro i; simp [y,edge]; split <;> simp_all
  have low : ∀ i, y i < 60 := by intro i; unfold y edge; split <;> omega
  have restore : transform (back k) (act k y) = y := by
    have hp : ∀ k i,
        (if k == 0 || k == 2 then pos k (pos k (pos k i)) else pos k (pos k i)) = i :=
      by decide +kernel
    have hc : ∀ k (j : Site),
        (if k == 0 || k == 2 then col k (col k (col k j.val)) else col k (col k j.val)) = j.val :=
      by decide +kernel
    funext i
    have p := hp k i
    have c := hc k ⟨y i,low i⟩
    cases ht : (k == 0 || k == 2) <;> simp [back,ht] at p c ⊢ <;> simp [transform,act,p,c]
  have h := agree_transform (agree_act same k) (back k)
  rw [restore] at h
  exact fun i => (h i).trans (same i).symm

theorem scores_act (k : Generator) (x : State) (m : Move) (z : Nat) :
    Scores (act k x) (mv k m) z ↔ Scores x m z := by
  constructor
  · rintro ⟨gs,h⟩
    exact ⟨k :: gs,h⟩
  · rintro ⟨gs,ht,hf,hz⟩
    have hm : ∀ k m, turn (back k) (mv k m) = m := by decide +kernel
    have he := agree_transform (undo_act k x) gs
    refine ⟨back k ++ gs,?_,?_,?_⟩
    · rw [show ∀ u v m, turn (u ++ v) m = turn v (turn u m)
            from fun _ _ _ => List.foldl_append,hm,ht]
    · exact (congrArg (fun s : State => edge (s 24))
        (show transform (back k ++ gs) (act k x) = transform gs (transform (back k) (act k x))
          from List.foldl_append)).trans ((he 24).trans hf)
    · rw [show ∀ u v s, transform (u ++ v) s = transform v (transform u s)
            from fun _ _ _ => List.foldl_append,code_congr (fun i _ => he i),hz]

theorem invariant : ∀ k x m, keep x m → keep (act k x) (mv k m) := by
  intro k x m h z hz
  rw [show inverse (mv k m) = mv k (inverse m) from
    (by decide +kernel : ∀ k m, inverse (mv k m) = mv k (inverse m)) k m,scores_act] at hz
  obtain ⟨t,ht,le⟩ := h z hz
  exact ⟨t,(scores_act _ _ _ _).mpr ht,le⟩


private theorem inverse_turn (gs : List Generator) (m : Move) :
    turn gs (inverse m) = inverse (turn gs m) := by
  induction gs generalizing m with
  | nil => rfl
  | cons k gs ih =>
    change turn gs (mv k (inverse m)) = _
    rw [(by decide +kernel : ∀ k m, mv k (inverse m) = inverse (mv k m)) k m]
    exact ih _

private theorem moved (gs : List Generator) (x : State) (m : Move) :
    transform gs (step x m) = step (transform gs x) (turn gs m) := by
  induction gs generalizing x m with
  | nil => rfl
  | cons k gs ih =>
    change transform gs (act k (step x m)) = _
    rw [show act k (step x m) = step (act k x) (mv k m) from equiv k x [m]]
    exact ih _ _

/-- The same transporter gives the same nine digits before and after
crossing the middle move, for either direction. -/
theorem scores_pivot (x : State) (m n : Move) (h : n = m ∨ n = inverse m) (z : Nat) :
    Scores (step (flip x) m) n z ↔ Scores x n z := by
  unfold Scores
  apply exists_congr
  intro gs
  apply and_congr_right
  intro ht
  have hm : turn gs m = 0 ∨ turn gs m = 8 := by
    rcases h with rfl | rfl
    · exact Or.inl ht
    · rw [inverse_turn] at ht
      exact Or.inr ((by decide +kernel : ∀ a, inverse a = 0 → a = 8) _ ht)
  have bf : body (flip x) = body x := by
    funext i
    by_cases hi : i.val < 24
    · simp [body,hi]
    · have e : flip x i = x i := by
        change x (if i.val < 24 then Fin.ofNat 60 (i.val ^^^ 2) else i) = _
        rw [ite_eq_right hi]
      simp [body,hi,e]
  have he : ∀ i ∈ still, edge (transform gs (step (flip x) m) i) = edge (transform gs x i) := by
    intro i hi
    have fixed : ∀ a : Move, a = 0 ∨ a = 8 → ∀ i ∈ still, src a i = i := by decide +kernel
    have big := (by decide +kernel : ∀ i ∈ still, ¬ i.val < 24) i hi
    have hb := congrFun (transform_body gs bf) i
    simp only [body,big,↓reduceIte] at hb
    rw [moved,step,fixed _ hm i hi,hb]
  rw [he 24 (by decide),code_congr he]

theorem exchange : ∀ x m, keep x m ∨ keep (step (flip x) m) (inverse m) := by
  intro x m
  by_cases h : keep x m
  · exact Or.inl h
  right
  intro z hz
  rw [(by decide +kernel : ∀ m, inverse (inverse m) = m) m,scores_pivot x m m (.inl rfl)] at hz
  apply Classical.byContradiction
  intro no
  apply h
  intro t ht
  refine ⟨z,hz,Nat.le_of_not_lt ?_⟩
  intro lt
  exact no ⟨t,(scores_pivot x m _ (.inr rfl) _).mpr ht,Nat.le_of_lt lt⟩

#print axioms invariant
#print axioms exchange
end Fto.Lower.TwistKey
