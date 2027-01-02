import Std

/-! Specification of lexicographic centre-colour enumeration. -/
namespace Fto.Lower.BalancedEnumeration
abbrev Colour := Fin 4
abbrev Counts := Colour → Nat
def dec (c : Counts) (x : Colour) : Counts := fun y => if y = x then c y - 1 else c y
def Fits (c : Counts) (w : List Colour) : Prop := ∀ x, w.count x = c x

def words : Nat → Counts → List (List Colour)
  | 0, c => if ∀ x, c x = 0 then [[]] else []
  | n+1, c => (List.finRange 4).flatMap fun x =>
      if 0 < c x then (words n (dec c x)).map (x :: ·) else []

theorem dec_same (c : Counts) (x : Colour) : dec c x x = c x - 1 := by simp [dec]
theorem dec_other (c : Counts) {x y : Colour} (h : y ≠ x) : dec c x y = c y := by simp [dec, h]

theorem fits_cons {c : Counts} {x : Colour} {w : List Colour} (hx : 0 < c x) :
    Fits c (x :: w) ↔ Fits (dec c x) w := by
  constructor
  · intro h y
    by_cases e : y = x
    · subst y
      have hh := h x
      rw [List.count_cons_self] at hh
      rw [dec_same]
      omega
    · rw [dec_other c e]
      have hh := h y
      rw [List.count_cons_of_ne (Ne.symm e)] at hh
      exact hh
  · intro h y
    by_cases e : y = x
    · subst y
      rw [List.count_cons_self]
      have hh := h x
      rw [dec_same] at hh
      omega
    · rw [List.count_cons_of_ne (Ne.symm e)]
      exact (h y).trans (dec_other c e)

theorem fits_head {c : Counts} {x : Colour} {w : List Colour}
    (h : Fits c (x :: w)) : 0 < c x := by
  have hh := h x
  rw [List.count_cons_self] at hh
  omega

theorem mem_words (n : Nat) (c : Counts) (w : List Colour) :
    w ∈ words n c ↔ w.length = n ∧ Fits c w := by
  induction n generalizing c w with
  | zero =>
    constructor
    · intro h
      unfold words at h
      split at h
      · rename_i hc
        have hw : w = [] := by simpa using h
        subst w
        exact ⟨rfl, fun x => by simpa using (hc x).symm⟩
      · simp at h
    · rintro ⟨hl,hc⟩
      have hw : w = [] := List.length_eq_zero_iff.mp hl
      subst w
      have hz : ∀ x, c x = 0 := fun x => by simpa using (hc x).symm
      simp [words, hz]
  | succ n ih =>
    constructor
    · intro h
      simp only [words, List.mem_flatMap] at h
      obtain ⟨x, _, hx⟩ := h
      by_cases hp : 0 < c x
      · simp only [if_pos hp, List.mem_map] at hx
        obtain ⟨v, hv, he⟩ := hx
        subst w
        obtain ⟨hl, hf⟩ := (ih _ _).mp hv
        exact ⟨by simp [hl], (fits_cons hp).mpr hf⟩
      · simp [hp] at hx
    · rintro ⟨hl,hf⟩
      cases w with
      | nil => simp at hl
      | cons x v =>
        have hp := fits_head hf
        have hv : v.length = n := by simpa using hl
        have hm : v ∈ words n (dec c x) :=
          (ih _ _).mpr ⟨hv, (fits_cons hp).mp hf⟩
        simp only [words, List.mem_flatMap]
        exact ⟨x, List.mem_finRange _, by
          rw [if_pos hp]
          exact List.mem_map.mpr ⟨v, hm, rfl⟩⟩

private theorem flatMap_nodup {α β : Type} {l : List α} {f : α → List β}
    (hl : l.Nodup) (hf : ∀ a ∈ l, (f a).Nodup)
    (hd : ∀ a ∈ l, ∀ b ∈ l, a ≠ b → ∀ v, v ∈ f a → v ∈ f b → False) :
    (l.flatMap f).Nodup := by
  induction l with
  | nil => simp
  | cons a l ih =>
    obtain ⟨ha, hl⟩ := List.nodup_cons.mp hl
    rw [List.flatMap_cons]
    apply List.nodup_append.mpr
    refine ⟨hf a (by simp), ?_, ?_⟩
    · apply ih hl
      · intro b hb; exact hf b (by simp [hb])
      · intro b hb c hc hne v hv hv'
        exact hd b (by simp [hb]) c (by simp [hc]) hne v hv hv'
    · intro v hv w hw eq
      subst w
      obtain ⟨b,hb,hvb⟩ := List.mem_flatMap.mp hw
      exact hd a (by simp) b (by simp [hb]) (fun e => ha (e ▸ hb)) v hv hvb

theorem words_nodup (n : Nat) (c : Counts) : (words n c).Nodup := by
  induction n generalizing c with
  | zero => simp [words]; split <;> simp
  | succ n ih =>
    unfold words
    apply flatMap_nodup (List.nodup_finRange 4)
    · intro x _
      split
      · exact List.Pairwise.map (x :: ·) (fun _ _ h e => h (List.cons.inj e).2) (ih _)
      · simp
    · intro x _ y _ hne v hx hy
      split at hx
      · obtain ⟨a,_,ha⟩ := List.mem_map.mp hx
        split at hy
        · obtain ⟨b,_,hb⟩ := List.mem_map.mp hy
          exact hne (List.cons.inj (ha.trans hb.symm)).1
        · simp at hy
      · simp at hx
/-- Count without constructing colour lists. -/
def size : Nat → Counts → Nat
  | 0, c => if ∀ x, c x = 0 then 1 else 0
  | n+1, c => ((List.finRange 4).map fun x =>
      if 0 < c x then size n (dec c x) else 0).sum

theorem length_words (n : Nat) (c : Counts) : (words n c).length = size n c := by
  induction n generalizing c with
  | zero => simp [words, size]; split <;> simp
  | succ n ih =>
    simp only [words, List.length_flatMap, size]
    congr 1
    apply List.map_congr_left
    intro x _
    split
    · simp [ih]
    · rfl

def tup (a b c d : Nat) : Counts := fun x =>
  if x = 0 then a else if x = 1 then b else if x = 2 then c else d

theorem colour_cases (x : Colour) : x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 := by
  have h : x.val = 0 ∨ x.val = 1 ∨ x.val = 2 ∨ x.val = 3 := by
    have := x.isLt
    omega
  rcases h with h | h | h | h
  · exact Or.inl (Fin.ext h)
  · exact Or.inr (Or.inl (Fin.ext h))
  · exact Or.inr (Or.inr (Or.inl (Fin.ext h)))
  · exact Or.inr (Or.inr (Or.inr (Fin.ext h)))

theorem dec_tup (a b c d : Nat) (i : Colour) :
    dec (tup a b c d) i =
      tup (if i = 0 then a-1 else a) (if i = 1 then b-1 else b)
          (if i = 2 then c-1 else c) (if i = 3 then d-1 else d) := by
  funext x
  rcases colour_cases i with h | h | h | h <;> subst i <;>
    rcases colour_cases x with h | h | h | h <;> subst x <;> simp [dec, tup]

theorem size_succ (n : Nat) (c : Counts) :
    size (n+1) c =
      (if 0 < c 0 then size n (dec c 0) else 0) +
      (if 0 < c 1 then size n (dec c 1) else 0) +
      (if 0 < c 2 then size n (dec c 2) else 0) +
      (if 0 < c 3 then size n (dec c 3) else 0) := by
  change _ = _
  simp [size, List.finRange_succ, Nat.add_assoc]

theorem size_tup_succ (n a b c d : Nat) :
    size (n+1) (tup a b c d) =
      (if 0 < a then size n (tup (a-1) b c d) else 0) +
      (if 0 < b then size n (tup a (b-1) c d) else 0) +
      (if 0 < c then size n (tup a b (c-1) d) else 0) +
      (if 0 < d then size n (tup a b c (d-1)) else 0) := by
  rw [size_succ]
  simp only [dec_tup]
  rfl

/-- The enumeration visits colours in native lexicographic order. -/
theorem words_sorted (n : Nat) (c : Counts) :
    (words n c).Pairwise (List.Lex (· < ·)) := by
  induction n generalizing c with
  | zero =>
    simp only [words]
    split <;> simp
  | succ n ih =>
    rw [words, List.pairwise_flatMap]
    constructor
    · intro x _
      split
      · rw [List.pairwise_map]
        exact (ih _).imp (fun h => List.Lex.cons h)
      · simp
    · apply (List.pairwise_lt_finRange 4).imp
      intro x y h u hu v hv
      split at hu
      · obtain ⟨a,_,ha⟩ := List.mem_map.mp hu
        split at hv
        · obtain ⟨b,_,hb⟩ := List.mem_map.mp hv
          subst u
          subst v
          exact List.Lex.rel h
        · simp at hv
      · simp at hu

end Fto.Lower.BalancedEnumeration
#print axioms Fto.Lower.BalancedEnumeration.mem_words
#print axioms Fto.Lower.BalancedEnumeration.words_nodup
