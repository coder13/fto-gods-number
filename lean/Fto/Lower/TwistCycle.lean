import Fto.Lower.Twist

/-! The twist commutes with every move. Cyclic shifts of solution words
are nevertheless unsafe because centre stickers of one colour can permute.
Reversal, with a frame change, is safe. -/
namespace Fto.Lower.Twist
open Orbit

set_option maxHeartbeats 100000000
set_option maxRecDepth 12000

private def toggle (i : Site) : Site :=
  if i.val < 24 then Fin.ofNat 60 (i.val ^^^ 2) else i

def flip (s : State) : State := s ∘ toggle

theorem central (s : State) (m : Move) : flip (step s m) = step (flip s) m := by
  have check : ∀ m i, src m (toggle i) = toggle (src m i) := by decide +kernel
  exact funext fun i => congrArg s (check m i)

theorem flip_run (s : State) (w : List Move) : flip (run s w) = run (flip s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change flip (run (step s m) w) = _
    rw [ih,central]
    rfl

/-- The initial six-turn block repeated twenty times permutes centres
of one colour. The rest undoes the constructive legality witness. -/
private def counterTail : List Move :=
  [1,0,3,9,11] ++ (List.replicate 19 [0,1,0,3,9,11]).flatten ++ undo (recipe [[],[1],[9]])

theorem cycling_fails :
    run target (0 :: counterTail) = frame 0 ∧ ¬ goal (run target (counterTail ++ [0])) := by
  have check : ∀ i, target (pull (0 :: counterTail) i) = frame 0 i := by decide +kernel
  have fail : ∀ r, ∃ i, target (pull (counterTail ++ [0]) i) ≠ frame r i := by decide +kernel
  constructor
  · exact funext fun i => (pull_run _ _ i).trans (check i)
  · rintro ⟨r,h⟩
    obtain ⟨i,ne⟩ := fail r
    exact ne ((pull_run _ _ i).symm.trans (congrFun h i))

private def toZero : Fin 12 → List Generator
  | 1 => [0,0,1,0]
  | 2 => [0,1,0,0]
  | 3 => [1]
  | 4 => [0,0]
  | 5 => [0,0,1]
  | 6 => [0,1,0]
  | 7 => [1,0,0]
  | 8 => [0]
  | 9 => [1,0,1]
  | 10 => [0,1]
  | 11 => [1,0]
  | _ => []

private theorem mapped (gs : List Generator) (s : State) (w : List Move) :
    run (transform gs s) (w.map (turn gs)) = transform gs (run s w) := by
  induction gs generalizing s w with
  | nil => rw [show turn [] = id from rfl,List.map_id]; rfl
  | cons g gs ih =>
    change _ = transform gs (act g (run s w))
    rw [equiv,← ih,List.map_map]
    rfl

theorem flipped_frame (r : Fin 12) (n : Nat) (h : within (flip (frame r)) n) :
    within target n := by
  have start : transform (toZero r) (flip (frame r)) = target :=
    funext ((by decide +kernel : ∀ r i, transform (toZero r) (flip (frame r)) i = target i) r)
  rw [← start]
  exact Orbit.expand (fun _ e => e.symm ▸ h) _ (transform_related _ _)

/-- Reverse the word and bring the flipped final frame back to target. -/
theorem reverse_solution {w : List Move} {r : Fin 12} (h : run target w = frame r) :
    goal (run target ((undo w).map (turn (toZero r)))) := by
  have start : transform (toZero r) (flip (frame r)) = target :=
    funext ((by decide +kernel : ∀ r i, transform (toZero r) (flip (frame r)) i = target i) r)
  have fin : flip target = solved := funext (by decide +kernel : ∀ i, flip target i = solved i)
  have he := ((run_eq _ _ _).mp h).symm
  rw [← start,mapped,← flip_run,he,fin]
  have hs : within solved 0 := ⟨[],by decide,0,
    funext (by decide +kernel : ∀ i, solved i = frame 0 i)⟩
  have hu : within (transform (toZero r) solved) 0 :=
    Orbit.expand (fun _ e => e.symm ▸ hs) _ (transform_related _ _)
  obtain ⟨v,l,e⟩ := hu
  have : v = [] := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero l)
  subst v
  exact e

/-- The second move code of the canonical pair, or 16 for a repeated
face. Opposite faces form their own two classes. -/
def rank (a b : Move) : Nat :=
  if face a == face b then 16 else
  (if descending a b || descending b a then 7
   else if (face a ∈ [0,1,2,5]) ↔ (face b ∈ [0,1,2,5]) then 1 else 3) +
    if a.val / 8 == b.val / 8 then 0 else 8

private theorem unchanged (gs : List Generator) (a b : Move) :
    rank (turn gs a) (turn gs b) = rank a b := by
  have stepRank : ∀ g a b, rank (mv g a) (mv g b) = rank a b := by decide +kernel
  induction gs generalizing a b with
  | nil => rfl
  | cons g gs ih => exact (ih (mv g a) (mv g b)).trans (stepRank g a b)

private theorem reverse_rank : ∀ a b, rank (inverse b) (inverse a) = rank a b := by
  decide +kernel

private theorem orient (a b : Move) (lt : rank a b < 16) :
    ∃ gs, transform gs target = target ∧ Mixed.keep (turn gs a) (turn gs b) := by
  have fix : ∀ gs ∈ Mixed.maps, ∀ i, transform gs target i = target i := by decide +kernel
  have cover : ∀ a b, rank a b < 16 →
      ∃ gs ∈ Mixed.maps, Mixed.keep (turn gs a) (turn gs b) := by
    unfold Mixed.keep
    decide +kernel
  obtain ⟨gs,hg,e⟩ := cover a b lt
  exact ⟨gs,funext (fix gs hg),e⟩

/-- A suffix can be rejected as soon as its final two moves form a
strictly smaller class than the chosen opening. For opposite faces the
order of the moves within the pair does not matter. -/
def OrderedBy (priority : Nat → Nat) (n : Move) (v : List Move) : Prop :=
  ∀ (p : List Move) (a b : Move), 0 :: n :: v = p ++ [a,b] → priority n.val ≤ priority (rank a b)

theorem ordered_by (priority : Nat → Nat) (last : ∀ k, k < 16 → priority k < priority 16) (d : Nat) :
    within target (d+2) ↔ ∃ n ∈ ([1,3,7,9,11,15] : List Move), ∃ v : List Move,
      v.length ≤ d ∧ normal v ∧ OrderedBy priority n v ∧ goal (run target (0 :: n :: v)) := by
  constructor
  · intro h
    obtain ⟨m,hm,w,l,e⟩ := (six d).mp h
    let P := fun k => ∃ (a b : Move) (u : List Move), u.length ≤ d ∧
      goal (run target (a :: b :: u)) ∧ priority (rank a b) = k
    obtain ⟨k,⟨a,b,u,le,g,eq⟩,least⟩ := minimum (P := P) (n := priority (rank 0 m)) ⟨0,m,w,l,e,rfl⟩
    have small : rank a b < 16 := by
      have hi : ∀ m, m ∈ ([1,3,7,9,11,15] : List Move) → rank 0 m < 16 := by decide +kernel
      have low := least _ ⟨0,m,w,l,e,rfl⟩
      have bound := last _ (hi m hm)
      have upper : ∀ a b, rank a b ≤ 16 := by decide +kernel
      have ne : rank a b ≠ 16 := by
        intro he
        rw [he] at eq
        omega
      exact Nat.lt_of_le_of_ne (upper _ _) ne
    obtain ⟨gs,fix,first,second⟩ := orient a b small
    let n := turn gs b
    have en : priority n.val = k := by
      have nn : ∀ m, m ∈ ([1,3,7,9,11,15] : List Move) → rank 0 m = m.val := by decide +kernel
      have he := unchanged gs a b
      rw [first] at he
      exact (congrArg priority ((nn n second).symm.trans he)).trans eq
    have goal_image : goal (run target (0 :: n :: u.map (turn gs))) := by
      have hg : within (run target (a :: b :: u)) 0 := ⟨[],by decide,g⟩
      have image : within (transform gs (run target (a :: b :: u))) 0 :=
        Orbit.expand (fun _ he => he.symm ▸ hg) _ (transform_related _ _)
      rw [← mapped,fix,List.map_cons,List.map_cons,first] at image
      obtain ⟨v,lv,hv⟩ := image
      have : v = [] := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero lv)
      subst v
      exact hv
    obtain ⟨v,lv,ev,nv⟩ := normalize (step (step target 0) n) (u.map (turn gs))
    rw [List.length_map] at lv
    have hit : goal (run target (0 :: n :: v)) := by
      change goal (run (step (step target 0) n) v)
      rw [ev]
      exact goal_image
    refine ⟨n,second,v,Nat.le_trans lv le,nv,?_,hit⟩
    intro p x y cut
    rw [cut] at hit
    obtain ⟨r,hr⟩ := hit
    have rev := reverse_solution (r := r) hr
    have hu : undo (p ++ [x,y]) = inverse y :: inverse x :: undo p := by simp [undo]
    rw [hu,List.map_cons,List.map_cons] at rev
    have len := congrArg List.length cut
    simp only [List.length_append,List.length_cons,List.length_nil] at len
    rw [en]
    exact least _ ⟨_,_,_,by rw [List.length_map,undo_length]; omega,rev,
      congrArg priority ((unchanged _ _ _).trans (reverse_rank x y))⟩
  · rintro ⟨n,_,v,l,_,_,g⟩
    exact ⟨0 :: n :: v,by simp; omega,g⟩

abbrev Ordered := OrderedBy id
theorem ordered_search (d : Nat) :
    within target (d+2) ↔ ∃ n ∈ ([1,3,7,9,11,15] : List Move), ∃ v : List Move,
      v.length ≤ d ∧ normal v ∧ Ordered n v ∧ goal (run target (0 :: n :: v)) :=
  ordered_by id (fun _ h => h) d

/-- The four 48-pair classes precede the two 8-pair classes. -/
def bySize (k : Nat) := if k = 7 then 12 else k
theorem ordered_size (d : Nat) :
    within target (d+2) ↔ ∃ n ∈ ([1,3,7,9,11,15] : List Move), ∃ v : List Move,
      v.length ≤ d ∧ normal v ∧ OrderedBy bySize n v ∧ goal (run target (0 :: n :: v)) :=
  ordered_by bySize (by intro k hk; change bySize k < 16; unfold bySize; split <;> omega) d

/-- The short suffix boundary never arises for a solution. -/
theorem notThree : ¬ within target 3 := by
  let sig := fun s : State => (s 0,s 8,s 24)
  have two : ∀ n : Move, ∀ r, sig (step (step target 0) n) ≠ sig (frame r) := by decide +kernel
  have three : ∀ n ∈ ([1,3,7,9,11,15] : List Move), ∀ m r, sig (step (step (step target 0) n) m) ≠ sig (frame r) :=
    by decide +kernel
  intro h
  obtain ⟨n,hn,v,l,r,e⟩ := (six 1).mp h
  cases v with
  | nil =>
    exact two n r (congrArg sig e)
  | cons m v =>
    have emp : v = [] := List.eq_nil_of_length_eq_zero (by simp at l; simp [l])
    subst v
    exact three n hn m r (congrArg sig e)

/-- Any successful normal suffix ends in an allowed pair, never rank 16. -/
theorem closing {n : Move} {v : List Move} (norm : normal v)
    (hit : goal (run target (0 :: n :: v))) :
    ∃ p a b, v = p ++ [a,b] ∧ allow a b = true ∧ rank a b < 16 := by
  have len : 2 ≤ v.length := by
    apply Nat.le_of_not_lt
    intro h
    exact notThree ⟨0 :: n :: v,by simp; omega,hit⟩
  generalize eq : v.reverse = w at *
  have hl : 2 ≤ w.length := by rw [← eq,List.length_reverse]; exact len
  cases w with
  | nil => simp at hl
  | cons b w =>
    cases w with
    | nil => simp at hl
    | cons a p =>
      have hv : v = p.reverse ++ [a,b] := by
        simpa using congrArg List.reverse eq
      have ha := norm p.reverse a b [] hv
      have good : ∀ a b, allow a b = true → rank a b < 16 := by decide +kernel
      exact ⟨_,_,_,hv,ha,good _ _ ha⟩

#print axioms flipped_frame
#print axioms closing
#print axioms ordered_size
#print axioms cycling_fails
#print axioms ordered_search
end Fto.Lower.Twist
