import Fto.Lower.NeighborPrefix

/-! Opposite-face block normalization. Concrete permutation identities are
checked in the kernel. Blocks use exponents modulo three. -/
namespace Fto.OppositeBlocks
open Fto

def lo (a : Fin 4) : Nat := #[0, 1, 2, 4][a.val]!
def hi (a : Fin 4) : Nat := #[7, 6, 3, 5][a.val]!
def axis (m : Move) : Fin 4 :=
  if m.val % 8 == 0 || m.val % 8 == 7 then 0
  else if m.val % 8 == 1 || m.val % 8 == 6 then 1
  else if m.val % 8 == 2 || m.val % 8 == 3 then 2 else 3

structure Block where
  a : Fin 4
  x : Fin 3
  y : Fin 3
  deriving DecidableEq, Repr

def faceWord (f : Nat) (x : Fin 3) : List Move :=
  if x.val == 0 then [] else
    [Fin.ofNat 16 (f + (if x.val == 1 then 0 else 8))]

def word (b : Block) : List Move := faceWord (lo b.a) b.x ++ faceWord (hi b.a) b.y

def update (m : Move) (x y : Fin 3) : Block :=
  let a := axis m
  let t : Fin 3 := if m.val < 8 then 1 else 2
  if m.val % 8 == lo a then ⟨a, x + t, y⟩ else ⟨a, x, y + t⟩

def empty (b : Block) : Bool := b.x == 0 && b.y == 0

def single (m : Move) : Block := update m 0 0

def action : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (action w i)

theorem run_apply (w : List Move) (s : State) (i : Site) :
    run s w i = s (action w i) := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change run (step s m) w i = _
    rw [ih]
    rfl

set_option maxHeartbeats 80000000 in
theorem update_action : ∀ (m : Move) (x y : Fin 3) (i : Site),
    action (m :: word ⟨axis m, x, y⟩) i = action (word (update m x y)) i := by
  decide +kernel

set_option maxHeartbeats 80000000 in
theorem update_cost : ∀ (m : Move) (x y : Fin 3),
    (word (update m x y)).length ≤ (word ⟨axis m, x, y⟩).length + 1 := by
  decide +kernel

set_option maxHeartbeats 80000000 in
theorem single_action : ∀ (m : Move) (i : Site),
    action (word (single m)) i = src m i := by decide +kernel

theorem single_cost : ∀ m : Move, (word (single m)).length ≤ 1 := by
  decide +kernel

theorem single_nonempty : ∀ m : Move, empty (single m) = false := by
  decide +kernel

theorem single_axis : ∀ m : Move, (single m).a = axis m := by
  decide +kernel

theorem update_axis (m : Move) (x y : Fin 3) : (update m x y).a = axis m := by
  simp [update]
  split <;> rfl

theorem empty_word (b : Block) (h : empty b = true) : word b = [] := by
  rcases b with ⟨a,x,y⟩
  simp [empty, Bool.and_eq_true] at h
  obtain ⟨hx,hy⟩ := h
  subst x; subst y
  simp [word, faceWord]

def push (m : Move) : List Block → List Block
  | [] => [single m]
  | b :: bs =>
    if _h : b.a = axis m then
      let c := update m b.x b.y
      if empty c then bs else c :: bs
    else single m :: b :: bs

def expand (bs : List Block) : List Move := bs.flatMap word

theorem action_append (u v : List Move) (i : Site) :
    action (u ++ v) i = action u (action v i) := by
  induction u with
  | nil => rfl
  | cons m u ih => simpa [action] using congrArg (src m) ih

theorem run_eq_of_action {u v : List Move} (h : ∀ i, action u i = action v i)
    (s : State) : run s u = run s v := by
  funext i
  rw [run_apply, run_apply, h]

theorem push_action (m : Move) (bs : List Block) (i : Site) :
    action (expand (push m bs)) i = action (m :: expand bs) i := by
  induction bs generalizing i with
  | nil =>
    simpa [push, expand, action_append, action] using single_action m i
  | cons b bs ih =>
    by_cases h : b.a = axis m
    · rcases b with ⟨a,x,y⟩
      change a = axis m at h
      subst a
      by_cases he : empty (update m x y) = true
      · have hw := empty_word (update m x y) he
        have ha := update_action m x y (action (expand bs) i)
        simp [hw, action] at ha
        simpa [push, he, expand, action_append, action] using ha.symm
      · have hf : empty (update m x y) = false := Bool.eq_false_iff.mpr he
        have ha := update_action m x y (action (expand bs) i)
        simpa [push, hf, expand, action_append, action] using ha.symm
    · simp [push, h, expand, action_append, action, single_action]

def normalize : List Move → List Block
  | [] => []
  | m :: w => push m (normalize w)

theorem normalize_action (w : List Move) (i : Site) :
    action (expand (normalize w)) i = action w i := by
  induction w generalizing i with
  | nil => rfl
  | cons m w ih =>
    rw [normalize, push_action]
    exact congrArg (src m) (ih i)

theorem normalize_run (w : List Move) (s : State) :
    run s (expand (normalize w)) = run s w :=
  run_eq_of_action (normalize_action w) s

theorem push_cost (m : Move) (bs : List Block) :
    (expand (push m bs)).length ≤ (expand bs).length + 1 := by
  cases bs with
  | nil => simpa [push, expand] using single_cost m
  | cons b bs =>
    by_cases h : b.a = axis m
    · rcases b with ⟨a,x,y⟩
      change a = axis m at h
      subst a
      by_cases he : empty (update m x y) = true
      · simp [push, he, expand, List.length_append]
        omega
      · have hf : empty (update m x y) = false := Bool.eq_false_iff.mpr he
        have hc := update_cost m x y
        simp [push, hf, expand, List.length_append]
        simp [word, faceWord] at hc ⊢
        omega
    · have hc := single_cost m
      simp [push, h, expand, List.length_append]
      omega

theorem normalize_cost (w : List Move) :
    (expand (normalize w)).length ≤ w.length := by
  induction w with
  | nil => simp [normalize, expand]
  | cons m w ih =>
    have h := push_cost m (normalize w)
    change (expand (push m (normalize w))).length ≤ w.length + 1
    omega

def apart (a : Fin 4) : List Block → Prop
  | [] => True
  | b :: _ => a ≠ b.a

def clean : List Block → Prop
  | [] => True
  | b :: bs => empty b = false ∧ apart b.a bs ∧ clean bs

theorem push_clean (m : Move) (bs : List Block) (h : clean bs) :
    clean (push m bs) := by
  cases bs with
  | nil =>
    simpa [push, clean, apart, single, update] using single_nonempty m
  | cons b bs =>
    obtain ⟨hb, ha, ht⟩ := h
    by_cases he : b.a = axis m
    · rcases b with ⟨a,x,y⟩
      change a = axis m at he
      subst a
      by_cases hc : empty (update m x y) = true
      · simpa [push, hc] using ht
      · have hf : empty (update m x y) = false := Bool.eq_false_iff.mpr hc
        simp only [push, dite_true, hf, Bool.false_eq_true, ↓reduceIte, clean]
        exact ⟨True.intro, by simpa only [update_axis] using ha, ht⟩
    · simp only [push, he, dite_false, clean, single_nonempty, true_and]
      have hs : apart (single m).a (b :: bs) := by
        simpa [apart, single_axis] using Ne.symm he
      exact ⟨hs, ⟨hb, ha, ht⟩⟩

theorem normalize_clean (w : List Move) : clean (normalize w) := by
  induction w with
  | nil => exact True.intro
  | cons m w ih => exact push_clean m (normalize w) ih

#print axioms update_action
#print axioms normalize_run
#print axioms normalize_cost
#print axioms normalize_clean
end Fto.OppositeBlocks
