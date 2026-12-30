import Fto.Captured

namespace Fto.Physical.Grouped
open Algebra Uniform Transposed Captured

abbrev Column := Fin 960

def bit (rows : Rows) (y : Colours) (j : Column) :=
  (rows (wordOf j) y).toNat.testBit (j.val % 32)

private theorem andFold {α : Type} (ds : List α) (read : α → Nat) (i b : Nat) :
    (ds.foldl (fun v d => v &&& read d) b).testBit i = true ↔
    b.testBit i = true ∧ ∀ d ∈ ds, (read d).testBit i = true := by
  induction ds generalizing b with
  | nil => simp
  | cons d ds ih => simp [ih,Nat.testBit_and,and_assoc]

theorem hit_iff (p : Plan) (rows : Rows) (y : Colours) (j : Column) :
    hit p rows (y,j) = true ↔ bit rows y j = true ∧
      ∀ d ∈ p.more, bit rows (y ∘ gather p d) j = true := by
  simp only [hit,wordEq,intersection,bit]
  exact andFold p.more (fun d => (rows (wordOf j) (y ∘ gather p d)).toNat) _ _

/-- A packed column j represents original column order j. -/
def Repacked (order : Column → Column) (original packed : Rows) : Prop :=
  ∀ y j, bit packed y j = bit original y (order j)

variable {G : Type} {group : Column → G} {mark : Colours → G → Bool}
  {order : Column → Column} {original packed : Rows}

/-- Extra group marks only cost more exact checks. -/
def Includes (packed : Rows) (group : Column → G) (mark : Colours → G → Bool) : Prop :=
  ∀ y j, bit packed y j = true → mark y (group j) = true

/-- Short-circuit on the first route missing this group. -/
def alive (p : Plan) (mark : Colours → G → Bool) (y : Colours) (g : G) :=
  mark y g && p.more.all fun d => mark (y ∘ gather p d) g

/-- The gate may retain additional words. It can stop as soon as any
group in the word survives. -/
def Retains (p : Plan) (group : Column → G) (mark : Colours → G → Bool)
    (gate : Colours → Fin 30 → Bool) : Prop :=
  ∀ y j, alive p mark y (group j) = true → gate y (wordOf j) = true

def check (p : Plan) (packed : Rows) (gate : Colours → Fin 30 → Bool) (a : Pair) :=
  gate a.1 (wordOf a.2) && hit p packed a

variable {p : Plan} {gate : Colours → Fin 30 → Bool}

theorem check_eq (layout : Repacked order original packed)
    (inc : Includes packed group mark) (keep : Retains p group mark gate)
    (y : Colours) (j : Column) :
    check p packed gate (y,j) = hit p original (y,order j) := by
  have eq : hit p packed (y,j) = hit p original (y,order j) := by
    apply Bool.eq_iff_iff.mpr
    simp only [hit_iff,layout _ _]
  rw [← eq]
  unfold check
  cases h : hit p packed (y,j) with
  | false => simp
  | true =>
    obtain ⟨first,more⟩ := (hit_iff _ _ _ _).mp h
    have pass := keep y j (Bool.and_eq_true_iff.mpr
      ⟨inc y j first,List.all_eq_true.mpr fun d hd => inc _ j (more d hd)⟩)
    simp [pass]

def scan (ys : List Colours) (test : Pair → Bool) :=
  (ys.flatMap fun y => (List.finRange 960).map fun j => (y,j)).filter test

/-- Decoding the retained pairs preserves multiplicity even if rows repeat. -/
theorem scan_perm (layout : Repacked order original packed)
    (perm : ((List.finRange 960).map order).Perm (List.finRange 960))
    (inc : Includes packed group mark) (keep : Retains p group mark gate)
    (ys : List Colours) :
    ((scan ys (check p packed gate)).map fun a => (a.1,order a.2)).Perm
      (scan ys (hit p original)) := by
  induction ys with
  | nil => simp [scan]
  | cons y ys ih =>
    unfold scan at *
    simp only [List.flatMap_cons,List.filter_append,List.map_append]
    apply List.Perm.append _ ih
    have hp := (perm.map fun j => (y,j)).filter (hit p original)
    rw [List.map_map] at hp
    apply List.Perm.trans _ hp
    suffices ∀ js : List Column,
        (((js.map fun j => (y,j)).filter (check p packed gate)).map fun a => (a.1,order a.2)) =
          (js.map fun j => (y,order j)).filter (hit p original) by
      rw [this]
      exact List.Perm.refl _
    intro js
    induction js with
    | nil => rfl
    | cons j js ih =>
      simp only [List.map_cons,List.filter_cons,check_eq layout inc keep]
      split <;> simp [ih]

theorem ofGroupedScan (layout : Repacked order original packed)
    (perm : ((List.finRange 960).map order).Perm (List.finRange 960))
    (inc : Includes packed group mark) (keep : Retains p group mark gate)
    (ys : List Colours) (covers : ∀ y, balanced y → y ∈ ys) {n : Nat}
    (count : (scan ys (check p packed gate)).length ≤ n) : AtMost p original n := by
  have eq := (scan_perm layout perm inc keep ys).length_eq
  rw [List.length_map] at eq
  exact ofScan ys covers (eq ▸ count : (scan ys (hit p original)).length ≤ n)

def byte (j : Column) : Fin 120 := ⟨j.val / 8,by omega⟩

def orEight (packed : Rows) (y : Colours) (g : Fin 120) :=
  (List.finRange 8).any fun i => bit packed y ⟨8*g.val+i.val,by omega⟩

theorem includesEight (packed : Rows) : Includes packed byte (orEight packed) := by
  intro y j h
  apply List.any_eq_true.mpr
  refine ⟨⟨j.val % 8,by omega⟩,List.mem_finRange _,?_⟩
  rw [← h]
  congr 1
  apply Fin.ext
  simp only [byte]
  omega

def anyFour (p : Plan) (mark : Colours → Fin 120 → Bool) (y : Colours) (w : Fin 30) :=
  (List.finRange 4).any fun i => alive p mark y ⟨4*w.val+i.val,by omega⟩

theorem retainsFour (p : Plan) (mark : Colours → Fin 120 → Bool) :
    Retains p byte mark (anyFour p mark) := by
  intro y j h
  apply List.any_eq_true.mpr
  refine ⟨⟨(j.val / 8) % 4,by omega⟩,List.mem_finRange _,?_⟩
  rw [← h]
  congr 1
  apply Fin.ext
  simp only [byte,wordOf]
  omega

theorem eightCount (layout : Repacked order original packed)
    (perm : ((List.finRange 960).map order).Perm (List.finRange 960))
    (p : Plan) (ys : List Colours) :
    (scan ys (check p packed (anyFour p (orEight packed)))).length =
      (scan ys (hit p original)).length := by
  simpa only [List.length_map] using
    (scan_perm layout perm (includesEight packed) (retainsFour p _) ys).length_eq

end Fto.Physical.Grouped
