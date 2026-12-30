import Fto.ShellProof

namespace Fto.Thin9
open Shell Algebra
attribute [local irreducible] Shell.page

def bits : List Edge → Nat
  | [] => 0
  | e :: es => (1 <<< e.val) ||| bits es

theorem bits_mem (e : Edge) (es : List Edge) (h : (bits es).testBit e.val = true) :
    e ∈ es := by
  induction es with
  | nil => simp [bits] at h
  | cons f es ih =>
    rw [bits, Nat.testBit_or, Bool.or_eq_true] at h
    rcases h with h | h
    · have eq := (by decide +kernel : ∀ a b : Edge,
        ((1 : Nat) <<< b.val).testBit a.val = true → a = b) e f h
      simp [eq]
    · exact List.mem_cons_of_mem _ (ih h)

def coords (i : Nat) : List (List Edge) → List (Index × Edge)
  | [] => []
  | es :: more => es.map (fun e => (Fin.ofNat 11520 i,e)) ++ coords (i+1) more

def check (i hi : Nat) : List (List Edge) → Bool
  | [] => i == hi
  | es :: more =>
    ((((reach (Fin.ofNat 11520 i) >>> 729) &&& (2^81-1)) ||| bits es) == 2^81-1) &&
      check (i+1) hi more

def Cert (lo hi n : Nat) (xs : List (Index × Edge)) : Prop :=
  xs.length = n ∧ ∀ j, lo ≤ j → j < hi → ∀ e : Edge,
    (reach (Fin.ofNat 11520 j)).testBit (addr 9 e) = true ∨ (Fin.ofNat 11520 j,e) ∈ xs

theorem checked (i hi n : Nat) (rows : List (List Edge))
    (h : check i hi rows = true) (hn : (coords i rows).length = n) :
    Cert i hi n (coords i rows) := by
  refine ⟨hn,?_⟩
  clear hn
  induction rows generalizing i with
  | nil =>
    simp [check] at h
    intro j hj hj'
    omega
  | cons es more ih =>
    rw [check,Bool.and_eq_true,beq_iff_eq] at h
    intro j hj hj' e
    rw [coords,List.mem_append]
    by_cases he : i = j
    · subst j
      have hb := congrArg (fun k : Nat => k.testBit e.val) h.1
      have full := (by decide +kernel : ∀ a : Edge, (2^81-1 : Nat).testBit a.val = true) e
      simp only [Nat.testBit_or,Nat.testBit_and,Nat.testBit_shiftRight,full,
        Bool.and_true,Bool.or_eq_true] at hb
      rcases hb with hit | miss
      · exact Or.inl hit
      · exact Or.inr (Or.inl (List.mem_map.mpr ⟨e,bits_mem e es miss,rfl⟩))
    · exact (ih (i+1) h.2 j (by omega) hj' e).imp_right Or.inr

theorem join {lo mid hi n m : Nat} {xs ys : List (Index × Edge)}
    (a : Cert lo mid n xs) (b : Cert mid hi m ys) : Cert lo hi (n+m) (xs ++ ys) := by
  refine ⟨by rw [List.length_append,a.1,b.1],?_⟩
  intro j hj hj' e
  rw [List.mem_append]
  by_cases h : j < mid
  · exact (a.2 j hj h e).imp_right Or.inl
  · exact (b.2 j (by omega) hj' e).imp_right Or.inr
end Fto.Thin9
