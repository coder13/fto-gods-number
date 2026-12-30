import Fto.GroupedSieve

namespace Fto.Physical.BuildScatter
open Algebra Uniform Transposed DeepUniform GroupedSieve

/-- Pack one word of a sparse bitmap. Duplicate writes are harmless. -/
def pack (xs : List Nat) (b : Nat) : UInt32 :=
  UInt32.ofNat (xs.foldl (fun v k =>
    if k / 32 = b then v ||| 2 ^ (k % 32) else v) 0)

theorem readPack (xs : List Nat) (i : Nat) :
    (pack xs (i / 32)).toNat.testBit (i % 32) = true ↔ i ∈ xs := by
  have aux (ks : List Nat) (v : Nat) :
      (ks.foldl (fun v k => if k / 32 = i / 32 then v ||| 2 ^ (k % 32) else v)
        v).testBit (i % 32) = true ↔ v.testBit (i % 32) = true ∨ i ∈ ks := by
    induction ks generalizing v with
    | nil => simp
    | cons k ks ih =>
      rw [List.foldl_cons, ih, List.mem_cons]
      split
      · have same : k % 32 = i % 32 ↔ i = k := by omega
        simp only [Nat.testBit_or, Nat.testBit_two_pow, Bool.or_eq_true,
          decide_eq_true_eq, same, or_assoc]
      · have ne : i ≠ k := by omega
        simp [ne]
  have hi : i % 32 < 32 := by omega
  rw [pack, UInt32.toNat_ofNat', Nat.testBit_mod_two_pow, decide_eq_true hi,
    Bool.true_and, aux]
  simp

/-- The CUDA host loop computes all 32 adjacent columns in one pass.
The row function extends the physical array to arbitrary colourings. -/
def masks (t : Table) (bad : Colours → Bool) (layout : Fin 960 → Fin 960) : Masks :=
  fun b y =>
    if hb : b < 30 then
      UInt32.ofNat ((List.finRange 32).foldl (fun v j =>
        let i : Fin 960 := ⟨32*b + j.val, by omega⟩
        if bad (y ∘ (t.fixed (layout i)).inv) then v ||| 2 ^ j.val else v) 0)
    else 0

private theorem readWord (f : Fin 32 → Bool) (k : Fin 32) :
    (UInt32.ofNat ((List.finRange 32).foldl (fun v j =>
      if f j then v ||| 2 ^ j.val else v) 0)).toNat.testBit k.val = f k := by
  have aux (js : List (Fin 32)) (v : Nat) :
      (js.foldl (fun v j => if f j then v ||| 2 ^ j.val else v) v).testBit k.val = true ↔
        v.testBit k.val = true ∨ (k ∈ js ∧ f k = true) := by
    induction js generalizing v with
    | nil => simp
    | cons j js ih =>
      rw [List.foldl_cons, ih, List.mem_cons]
      by_cases e : k = j
      · subst j
        cases f k <;> simp [Nat.testBit_or]
      · have ne : j.val ≠ k.val := fun h => e (Fin.ext h.symm)
        cases f j <;> simp [Nat.testBit_or, ne, e]
  rw [UInt32.toNat_ofNat', Nat.testBit_mod_two_pow, decide_eq_true k.isLt, Bool.true_and]
  apply Bool.eq_iff_iff.mpr
  rw [aux]
  simp

theorem readMasks (t : Table) (bad : Colours → Bool) (σ : Fin 960 → Fin 960)
    (y : Colours) (i : Fin 960) :
    Grouped.bit (exactRows (masks t bad σ)) y i = bad (y ∘ (t.fixed (σ i)).inv) := by
  let k : Fin 32 := ⟨i.val % 32, by omega⟩
  have hb : i.val / 32 < 30 := by omega
  let col (j : Fin 32) : Fin 960 := ⟨32*(i.val/32) + j.val, by omega⟩
  have eq : col k = i := by apply Fin.ext; simp only [col,k]; omega
  change (masks t bad σ (i.val / 32) y).toNat.testBit k.val = _
  rw [masks, dite_eq_left hb]
  exact (readWord (fun j => bad (y ∘ (t.fixed (σ (col j))).inv)) k).trans
    (by rw [eq])

theorem repacked (t : Table) (bad : Colours → Bool) :
    Grouped.Repacked order (exactRows (masks t bad id)) (exactRows (masks t bad order)) := by
  intro y i
  rw [readMasks, readMasks]
  rfl

theorem scatter (t : Table) (bad : Colours → Bool)
    (complete : ∀ z ∈ t.failures, bad z = true) :
    Scatter8 t (masks t bad order) := by
  intro i z hz
  change Grouped.bit (exactRows (masks t bad order)) (z ∘ (t.fixed (order i)).val) i = true
  rw [readMasks]
  have cancel (p : Uniform.Perm) : (z ∘ p.val) ∘ p.inv = z := by
    funext j
    simp [p.cancel]
  rw [cancel]
  exact complete z hz

def bitmap (key : Colours → Nat) (xs : List Colours) (y : Colours) :=
  (pack (xs.map key) (key y / 32)).toNat.testBit (key y % 32)

theorem built (t : Table) (key : Colours → Nat) (xs : List Colours)
    (covers : ∀ z ∈ t.failures, key z ∈ xs.map key) :
    let bad := bitmap key xs
    Scatter8 t (masks t bad order) ∧
      Grouped.Repacked order (exactRows (masks t bad id)) (exactRows (masks t bad order)) :=
  ⟨scatter _ _ (fun z hz => (readPack _ _).mpr (covers z hz)), repacked _ _⟩

/-- When the input includes every rotated seed, there is no further
scatter hypothesis, even if the key function has collisions. -/
theorem fromOrbit (seeds : List Colours) (key : Colours → Nat) :
    let t := CornerSpan.table seeds
    let bad := bitmap key (CornerSpan.orbit seeds)
    Scatter8 t (masks t bad order) ∧
      Grouped.Repacked order (exactRows (masks t bad id)) (exactRows (masks t bad order)) := by
  apply built
  intro z hz
  obtain ⟨x,hx,r,rfl⟩ := CornerSpan.listed.mp hz
  apply List.mem_map_of_mem
  exact List.mem_flatMap.mpr ⟨x,hx,List.mem_map.mpr ⟨r,List.mem_finRange _,rfl⟩⟩

end Fto.Physical.BuildScatter
