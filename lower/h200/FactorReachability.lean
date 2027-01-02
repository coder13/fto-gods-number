import Fto.Model

/-! Lossless block encoding for the symbolic reachable-set construction.
    The native decision diagram is not itself kernel verified. -/
namespace Fto.Construct23.FactorReachability
open Fto

def block (i : Site) : Fin 4 :=
  if i.val < 24 then 0
  else if i.val < 36 then 1
  else if (i.val - 36) / 3 ∈ ([3,4,6,7] : List Nat) then 2 else 3

set_option maxHeartbeats 8000000 in
theorem block_src : ∀ (m : Move) (i : Site), block (src m i) = block i := by
  decide +kernel

abbrev Part := (k : Fin 4) → {i : Site // block i = k} → Nat

def encode (s : State) : Part := fun _ i => s i.val

def movePart (p : Part) (m : Move) : Part := fun k i =>
  p k ⟨src m i.val, (block_src m i.val).trans i.property⟩

theorem encode_step (s : State) (m : Move) :
    encode (step s m) = movePart (encode s) m := rfl

theorem encode_injective : Function.Injective encode := by
  intro s t h
  funext i
  exact congrArg (fun p : Part => p (block i) ⟨i,rfl⟩) h

/-- Iterated union of the seed and the images under all moves. -/
def ball {α : Type} (act : α → Move → α) (seed : α → Prop) : Nat → α → Prop
  | 0, x => seed x
  | n+1, x => ball act seed n x ∨
      ∃ y m, ball act seed n y ∧ act y m = x

theorem map_ball {α β : Type} (f : α → β) (a : α → Move → α)
    (b : β → Move → β) (seed : α → Prop)
    (comm : ∀ x m, f (a x m) = b (f x) m) (n : Nat) (y : β) :
    ball b (fun z => ∃ x, seed x ∧ f x = z) n y ↔
      ∃ x, ball a seed n x ∧ f x = y := by
  induction n generalizing y with
  | zero => rfl
  | succ n ih =>
    constructor
    · intro h
      rcases h with h | ⟨z,m,hz,he⟩
      · obtain ⟨x,hx,hxy⟩ := (ih y).mp h
        exact ⟨x, Or.inl hx, hxy⟩
      · obtain ⟨x,hx,rfl⟩ := (ih z).mp hz
        exact ⟨a x m, Or.inr ⟨x,m,hx,rfl⟩, (comm x m).trans he⟩
    · rintro ⟨x,hx,rfl⟩
      rcases hx with hx | ⟨z,m,hz,rfl⟩
      · exact Or.inl ((ih _).mpr ⟨x,hx,rfl⟩)
      · exact Or.inr ⟨f z,m,(ih _).mpr ⟨z,hz,rfl⟩,(comm z m).symm⟩

def partSeed (p : Part) := ∃ s, goal s ∧ encode s = p

theorem part_ball (s : State) (n : Nat) :
    ball movePart partSeed n (encode s) ↔ ball step goal n s := by
  rw [show partSeed = (fun p => ∃ t, goal t ∧ encode t = p) from rfl,
    map_ball encode step movePart goal encode_step]
  constructor
  · rintro ⟨t,ht,he⟩
    exact encode_injective he ▸ ht
  · intro h
    exact ⟨s,h,rfl⟩

theorem inverse_inverse : ∀ m : Move, inverse (inverse m) = m := by
  decide +kernel

def reverseWord : List Move → List Move
  | [] => []
  | m :: w => reverseWord w ++ [inverse m]

theorem reverse_length (w : List Move) : (reverseWord w).length = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih => simp [reverseWord,ih]

theorem run_reverse (s : State) (w : List Move) :
    run (run s w) (reverseWord w) = s := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    rw [reverseWord, run_append]
    change step (run (run (step s m) w) (reverseWord w)) (inverse m) = s
    rw [ih, undo_step]

theorem ball_iff_within (s : State) (n : Nat) :
    ball step goal n s ↔ within s n := by
  induction n generalizing s with
  | zero =>
    constructor
    · intro h
      exact ⟨[], by simp, h⟩
    · rintro ⟨w,hw,hg⟩
      have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
      subst w
      exact hg
  | succ n ih =>
    constructor
    · intro h
      rcases h with h | ⟨t,m,ht,he⟩
      · obtain ⟨w,hw,hg⟩ := (ih s).mp h
        exact ⟨w,by omega,hg⟩
      · obtain ⟨w,hw,hg⟩ := (ih t).mp ht
        subst s
        exact ⟨inverse m :: w,by simp; omega,by
          change goal (run (step (step t m) (inverse m)) w)
          rw [undo_step]
          exact hg⟩
    · rintro ⟨w,hw,hg⟩
      cases w with
      | nil =>
        have h : ball step goal n s := (ih s).mpr ⟨[],by simp, hg⟩
        exact Or.inl h
      | cons m w =>
        have h : ball step goal n (step s m) := (ih _).mpr
          ⟨w,by simp at hw; omega,hg⟩
        exact Or.inr ⟨step s m,inverse m,h,undo_step s m⟩

theorem part_ball_iff_within (s : State) (n : Nat) :
    ball movePart partSeed n (encode s) ↔ within s n :=
  (part_ball s n).trans (ball_iff_within s n)

theorem global_gate : upper 23 ↔
    ∀ s, legal s → ball movePart partSeed 23 (encode s) := by
  constructor
  · intro h s hs
    exact (part_ball_iff_within s 23).mpr (h s hs)
  · intro h s hs
    exact (part_ball_iff_within s 23).mp (h s hs)

#print axioms global_gate
#print axioms part_ball_iff_within
end Fto.Construct23.FactorReachability
