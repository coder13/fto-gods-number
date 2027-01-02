import Std

/-! Factoradic ranks for permutations of a finite list. -/
namespace Fto.Lower.PermutationIndex
set_option linter.unusedSectionVars false
variable {α : Type} [BEq α] [LawfulBEq α] [EquivBEq α]

def factorial : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * factorial n

def rank (pool : List α) : List α → Nat
  | [] => 0
  | x::xs => pool.idxOf x + pool.length * rank (pool.erase x) xs

theorem ofFn_nodup {n : Nat} (f : Fin n → α) (hf : Function.Injective f) :
    (List.ofFn f).Nodup := by
  induction n with
  | zero => simp [List.ofFn_zero]
  | succ n ih =>
    rw [List.ofFn_succ, List.nodup_cons]
    refine ⟨?_, ih _ (fun _ _ h => Fin.succ_inj.mp (hf h))⟩
    intro h
    obtain ⟨i, hi⟩ := List.mem_ofFn.mp h
    exact (Fin.succ_ne_zero i) (hf hi)

theorem perm_of_nodup_subset (xs pool : List α) (hn : xs.Nodup)
    (hs : xs ⊆ pool) (hl : xs.length = pool.length) : xs.Perm pool := by
  induction xs generalizing pool with
  | nil =>
    cases pool with
    | nil => exact .refl _
    | cons a l => simp at hl
  | cons x xs ih =>
    have hm : x ∈ pool := hs (by simp)
    have hn' := List.nodup_cons.mp hn
    have hs' : xs ⊆ pool.erase x := by
      intro y hy
      have hne : y ≠ x := fun he => hn'.1 (he ▸ hy)
      exact (List.mem_erase_of_ne hne).mpr (hs (by simp [hy]))
    have hl' : xs.length = (pool.erase x).length := by
      rw [List.length_erase_of_mem hm]
      simp only [List.length_cons] at hl
      omega
    exact ((ih _ hn'.2 hs' hl').cons x).trans (List.perm_cons_erase hm).symm

theorem ofFn_perm {n : Nat} (f : Fin n → Fin n) (hf : Function.Injective f) :
    (List.ofFn f).Perm (List.finRange n) :=
  perm_of_nodup_subset _ _ (ofFn_nodup f hf)
    (fun _ _ => List.mem_finRange _) (by simp)

private theorem tail_perm {x : α} {xs pool : List α}
    (h : (x::xs).Perm pool) : xs.Perm (pool.erase x) := by
  simpa only [List.erase_cons_head] using h.erase x

private theorem head_lt {x : α} {xs pool : List α}
    (h : (x::xs).Perm pool) : pool.idxOf x < pool.length :=
  List.idxOf_lt_length_of_mem (h.mem_iff.mp (by simp))

theorem rank_bound (xs pool : List α) (h : xs.Perm pool) :
    rank pool xs < factorial pool.length := by
  induction xs generalizing pool with
  | nil =>
    have hp := h.nil_eq
    subst pool
    change 0 < 1
    decide
  | cons x xs ih =>
    have ht := ih (pool.erase x) (tail_perm h)
    have hx := head_lt h
    have hl : (pool.erase x).length = xs.length := (tail_perm h).length_eq.symm
    have hp : pool.length = xs.length + 1 := h.length_eq.symm
    rw [hl] at ht
    rw [hp, factorial]
    change pool.idxOf x + pool.length * rank (pool.erase x) xs <
      (xs.length + 1) * factorial xs.length
    have hm := Nat.mul_le_mul_left pool.length
      (show rank (pool.erase x) xs + 1 ≤ factorial xs.length from ht)
    rw [Nat.mul_add, Nat.mul_one] at hm
    rw [← hp]
    omega

private theorem idx_equal {x y : α} {pool : List α}
    (hx : x ∈ pool) (hy : y ∈ pool) (h : pool.idxOf x = pool.idxOf y) : x = y := by
  have ex := List.getElem_idxOf (List.idxOf_lt_length_of_mem hx)
  have ey := List.getElem_idxOf (List.idxOf_lt_length_of_mem hy)
  simp only [h] at ex
  exact ex.symm.trans ey

theorem rank_injective (xs ys pool : List α) (hx : xs.Perm pool) (hy : ys.Perm pool)
    (h : rank pool xs = rank pool ys) : xs = ys := by
  induction xs generalizing ys pool with
  | nil =>
    have hp := hx.nil_eq
    subst pool
    exact hy.eq_nil.symm
  | cons x xs ih =>
    cases ys with
    | nil =>
      have := hx.length_eq
      have := hy.length_eq
      simp at *
      omega
    | cons y ys =>
      have hl : 0 < pool.length := Nat.zero_lt_of_lt (head_lt hx)
      have ha := head_lt hx
      have hb := head_lt hy
      have he : pool.idxOf x + pool.length * rank (pool.erase x) xs =
          pool.idxOf y + pool.length * rank (pool.erase y) ys := h
      have hm := congrArg (· % pool.length) he
      simp only [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt ha,
        Nat.mod_eq_of_lt hb] at hm
      have e : x = y := idx_equal (hx.mem_iff.mp (by simp)) (hy.mem_iff.mp (by simp)) hm
      subst y
      have hd := congrArg (· / pool.length) he
      simp only [Nat.add_mul_div_left _ _ hl, Nat.div_eq_of_lt ha, Nat.zero_add] at hd
      exact congrArg (List.cons x) (ih ys (pool.erase x) (tail_perm hx) (tail_perm hy) hd)

end Fto.Lower.PermutationIndex
#print axioms Fto.Lower.PermutationIndex.rank_bound
#print axioms Fto.Lower.PermutationIndex.rank_injective
