import Std

/-! Finite indexing and disjoint scheduling for the native target enumerator.
The concrete action, legality, and canonicalization are separate obligations. -/
namespace Fto.Lower.TargetSchedule

def pack {a b : Nat} (x : Fin a) (y : Fin b) : Nat :=
  b * x.val + y.val

theorem pack_lt {a b : Nat} (x : Fin a) (y : Fin b) :
    pack x y < a * b := by
  unfold pack
  have h := Nat.mul_le_mul_right b (show x.val + 1 ≤ a from x.isLt)
  rw [Nat.add_mul, Nat.one_mul] at h
  rw [Nat.mul_comm b x.val]
  omega

theorem pack_div {a b : Nat} (x : Fin a) (y : Fin b) :
    pack x y / b = x.val := by
  have hb : 0 < b := Nat.zero_lt_of_lt y.isLt
  unfold pack
  rw [Nat.mul_add_div hb, Nat.div_eq_of_lt y.isLt, Nat.add_zero]

theorem pack_mod {a b : Nat} (x : Fin a) (y : Fin b) :
    pack x y % b = y.val := by
  unfold pack
  rw [Nat.mul_add_mod, Nat.mod_eq_of_lt y.isLt]

theorem pack_injective {a b : Nat} {x x' : Fin a} {y y' : Fin b}
    (h : pack x y = pack x' y') : x = x' ∧ y = y' := by
  constructor
  · apply Fin.ext
    exact (pack_div x y).symm.trans ((congrArg (· / b) h).trans (pack_div x' y'))
  · apply Fin.ext
    exact (pack_mod x y).symm.trans ((congrArg (· % b) h).trans (pack_mod x' y'))

/-- Every bounded linear index decodes, including the last index. -/
theorem unpack {a b i : Nat} (hb : 0 < b) (hi : i < a * b) :
    ∃ x : Fin a, ∃ y : Fin b, pack x y = i := by
  have hx : i / b < a := (Nat.div_lt_iff_lt_mul hb).2 hi
  refine ⟨⟨i / b, hx⟩, ⟨i % b, Nat.mod_lt i hb⟩, ?_⟩
  exact Nat.div_add_mod i b

def shard (total count j : Nat) : List Nat :=
  (List.range total).filter (fun i => i % count == j)

theorem mem_shard {total count j i : Nat} :
    i ∈ shard total count j ↔ i < total ∧ i % count = j := by
  simp [shard, List.mem_filter, List.mem_range]

theorem shard_exists {total count i : Nat} (hc : 0 < count) (hi : i < total) :
    ∃ j, j < count ∧ i ∈ shard total count j := by
  exact ⟨i % count, Nat.mod_lt _ hc, mem_shard.mpr ⟨hi, rfl⟩⟩

theorem shard_unique {total count j k i : Nat}
    (hj : i ∈ shard total count j) (hk : i ∈ shard total count k) : j = k :=
  (mem_shard.mp hj).2.symm.trans (mem_shard.mp hk).2

/-- Nested edge, centre-pair and corner ranks have unique coordinates. -/
theorem triple_unique {e p c : Nat}
    {x x' : Fin e} {y y' : Fin p} {z z' : Fin c}
    (h : pack (⟨pack x y, pack_lt x y⟩ : Fin (e*p)) z =
         pack (⟨pack x' y', pack_lt x' y'⟩ : Fin (e*p)) z') :
    x = x' ∧ y = y' ∧ z = z' := by
  obtain ⟨hxy, hz⟩ := pack_injective h
  have hxy' : pack x y = pack x' y' := congrArg Fin.val hxy
  obtain ⟨hx, hy⟩ := pack_injective hxy'
  exact ⟨hx, hy, hz⟩

/-- Filtering canonical representatives after partitioning preserves all
canonical targets, provided the raw index enumeration is complete. -/
theorem canonical_in_shard {total count : Nat} (hc : 0 < count)
    (canonical : Nat → Bool) (i : Nat) (hi : i < total) (hk : canonical i = true) :
    ∃ j, j < count ∧ i ∈ (shard total count j).filter canonical := by
  obtain ⟨j, hj, hm⟩ := shard_exists hc hi
  exact ⟨j, hj, List.mem_filter.mpr ⟨hm, hk⟩⟩

/-- A body hash can assign shards without being injective. The full index,
not the hash, remains the identity of a target. -/
def owned (total count : Nat) (owner : Nat → Fin count) (j : Fin count) : List Nat :=
  (List.range total).filter (fun i => owner i == j)

theorem mem_owned {total count i : Nat} {owner : Nat → Fin count} {j : Fin count} :
    i ∈ owned total count owner j ↔ i < total ∧ owner i = j := by
  simp [owned, List.mem_filter, List.mem_range]

theorem owned_exists_unique {total count i : Nat} (owner : Nat → Fin count)
    (hi : i < total) : ∃ j : Fin count, i ∈ owned total count owner j ∧
      ∀ k, i ∈ owned total count owner k → k = j := by
  refine ⟨owner i, mem_owned.mpr ⟨hi, rfl⟩, ?_⟩
  intro k hk
  exact (mem_owned.mp hk).2.symm

/-- The scheduler's three raw coordinates use these bounds. Canonical
filtering may remove duplicates but may not remove a canonical target. -/
def edgeCount : Nat := 416888
def colourCount : Nat := 369600
def cornerCount : Nat := 11520
def rawCount : Nat := (edgeCount * (colourCount * colourCount)) * cornerCount

def index (e : Fin edgeCount) (a b : Fin colourCount) (c : Fin cornerCount) : Nat :=
  pack (⟨pack e (⟨pack a b, pack_lt a b⟩ : Fin (colourCount * colourCount)),
         pack_lt e ⟨pack a b, pack_lt a b⟩⟩ : Fin (edgeCount * (colourCount * colourCount))) c

theorem index_lt (e : Fin edgeCount) (a b : Fin colourCount) (c : Fin cornerCount) :
    index e a b c < rawCount := by
  exact pack_lt _ _

theorem index_unique {e e' : Fin edgeCount} {a a' b b' : Fin colourCount}
    {c c' : Fin cornerCount} (h : index e a b c = index e' a' b' c') :
    e = e' ∧ a = a' ∧ b = b' ∧ c = c' := by
  unfold index at h
  obtain ⟨heab, hc⟩ := pack_injective h
  have heab' := congrArg Fin.val heab
  obtain ⟨he, hab⟩ := pack_injective heab'
  have hab' := congrArg Fin.val hab
  obtain ⟨ha, hb⟩ := pack_injective hab'
  exact ⟨he, ha, hb, hc⟩

theorem index_surjective (i : Nat) (hi : i < rawCount) :
    ∃ e a b c, index e a b c = i := by
  have hc : 0 < cornerCount := by decide
  have hab : 0 < colourCount * colourCount := by decide
  obtain ⟨ea, c, hc'⟩ := unpack hc hi
  obtain ⟨e, ab, hab'⟩ := unpack hab ea.isLt
  obtain ⟨a, b, hb'⟩ := unpack (show 0 < colourCount by decide) ab.isLt
  refine ⟨e, a, b, c, ?_⟩
  have habEq : (⟨pack a b, pack_lt a b⟩ : Fin (colourCount * colourCount)) = ab :=
    Fin.ext hb'
  have heaEq : (⟨pack e (⟨pack a b, pack_lt a b⟩ : Fin (colourCount * colourCount)),
      pack_lt e _⟩ : Fin (edgeCount * (colourCount * colourCount))) = ea := by
    apply Fin.ext
    simpa only [habEq] using hab'
  change pack _ c = i
  rw [heaEq]
  exact hc'

/-- If every canonical target in its assigned shard has a certificate,
then every canonical target has a certificate. Empty shards are harmless. -/
theorem scheduled_coverage {count total : Nat} (owner : Nat → Fin count)
    (canonical : Nat → Bool) (cert : Nat → Prop)
    (checked : ∀ j i, i ∈ (owned total count owner j).filter canonical → cert i)
    {i : Nat} (hi : i < total) (hc : canonical i = true) : cert i := by
  apply checked (owner i) i
  apply List.mem_filter.mpr
  exact ⟨mem_owned.mpr ⟨hi, rfl⟩, hc⟩

/-- Coverage transfers from canonical representatives to the underlying
positions once the concrete normalizer is shown to preserve solvability. -/
theorem normalized_coverage {X : Type} (normal : X → Nat)
    (canonical : Nat → Bool) (cert : Nat → Prop) (solvable : X → Prop)
    (bound : ∀ x, normal x < rawCount)
    (isCanonical : ∀ x, canonical (normal x) = true)
    (transfer : ∀ x, cert (normal x) → solvable x)
    {count : Nat} (owner : Nat → Fin count)
    (checked : ∀ j i, i ∈ (owned rawCount count owner j).filter canonical → cert i) :
    ∀ x, solvable x := by
  intro x
  exact transfer x (scheduled_coverage owner canonical cert checked (bound x) (isCanonical x))

end Fto.Lower.TargetSchedule
