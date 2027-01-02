import Fto.Lower.GlobalTemplate

/-! Consequences of the two-hexagon experiment. The bit-packed native
enumeration and its symmetry transport are external premises. -/
namespace Fto.PairPruning
open Fto.Lower

def axis (m : Move) : Nat :=
  match face m with
  | 0 | 7 => 0
  | 1 | 6 => 1
  | 2 | 3 => 2
  | _ => 3

def charge (m : Move) : Nat := if [0,1,2,5].contains (face m) then 1 else 0
def countA (w : List Move) : Nat := (w.map charge).sum

def separate : Nat → List Move → Prop
  | _, [] => True
  | last, m :: w => axis m ≠ last ∧ separate (axis m) w

private theorem transition : ∀ a b : Move, axis b ≠ axis a → allow a b = true := by
  decide +kernel

/-- An axis-separated witness obeys the native normal order. -/
theorem ordered {last : Nat} {w : List Move} (h : separate last w) : normal w := by
  intro p a b q eq
  subst w
  induction p generalizing last with
  | nil =>
    simp only [List.nil_append, separate] at h
    exact transition a b h.2.1
  | cons m p ih =>
    simp only [List.cons_append, separate] at h
    exact ih h.2

/-- Entry with d remaining moves, a of them on A. A previous axis of
four denotes a free boundary. Terminal entries accept every boundary. -/
def entry (P : State → Prop) (x : State) (last : Nat) : Nat → Nat → Prop
  | 0, a => a = 0 ∧ P x
  | d+1, a => ∃ m b, axis m ≠ last ∧ charge m + b = a ∧
      entry P (step x m) (axis m) d b

theorem entry_iff (P : State → Prop) (x : State) (last d a : Nat) :
    entry P x last d a ↔ ∃ w : List Move, separate last w ∧ w.length = d ∧
      countA w = a ∧ P (run x w) := by
  induction d generalizing x last a with
  | zero =>
    constructor
    · rintro ⟨rfl,h⟩
      exact ⟨[],trivial,rfl,rfl,h⟩
    · rintro ⟨w,_,l,c,h⟩
      obtain rfl := List.length_eq_zero_iff.mp l
      exact ⟨c.symm,h⟩
  | succ d ih =>
    constructor
    · rintro ⟨m,b,hm,e,h⟩
      obtain ⟨w,sep,l,c,g⟩ := (ih _ _ _).mp h
      refine ⟨m::w,⟨hm,sep⟩,by simp [l],?_,g⟩
      simpa [countA] using (congrArg (charge m + ·) c).trans e
    · rintro ⟨w,sep,l,c,g⟩
      cases w with
      | nil => contradiction
      | cons m w =>
        refine ⟨m,countA w,sep.1,?_,(ih _ _ _).mpr ⟨w,sep.2,?_,rfl,g⟩⟩
        · simpa [countA] using c
        · exact Nat.succ.inj l

variable {I : Type} {P : I → State → Prop} {x : State} {last : Nat}

/-- Intersecting signatures can allow a different word for each mark.
The common counts 6,6 always survive, given the measured entries. -/
theorem shared_counts (hit : ∀ i, entry (P i) x last 12 6) (n : Nat) (hn : 12 ≤ n) :
    ∃ a b : Nat, a + b ≤ n ∧ ∀ i, ∃ w : List Move,
      separate last w ∧ normal w ∧ w.length = a+b ∧
      countA w = a ∧ P i (run x w) := by
  refine ⟨6,6,hn,?_⟩
  intro i
  obtain ⟨w,hs,l,c,g⟩ := (entry_iff _ _ _ _ _).mp (hit i)
  exact ⟨w,hs,ordered hs,l,c,g⟩

/-- Each bound is admissible under its own nonnegative class prices.
The two summed prices may each consume one unit, scaled by any common
denominator D. The marks may use different words and prices. -/
theorem partition_cap (hit : ∀ i, entry (P i) x last 12 6)
    (A B h : I → Nat)
    (valid : ∀ i w, separate last w → P i (run x w) →
      h i ≤ countA w * A i + (w.length - countA w) * B i)
    (marks : List I) (D : Nat)
    (ha : (marks.map A).sum ≤ D) (hb : (marks.map B).sum ≤ D) :
    (marks.map h).sum ≤ 12 * D := by
  have aux (ids : List I) :
      (ids.map h).sum ≤ 6 * (ids.map A).sum + 6 * (ids.map B).sum := by
    induction ids with
    | nil => simp
    | cons i ids ih =>
      obtain ⟨w,hs,l,c,g⟩ := (entry_iff _ _ _ _ _).mp (hit i)
      have hi := valid i w hs g
      rw [l,c] at hi
      simp only [List.map_cons,List.sum_cons]
      omega
  have := aux marks
  omega

/-- The full chiral one-side goal requires every hexagon in the same
frame. Every such word is feasible for every pair on that side. -/
theorem dominance (H : State → Fin 12 → Fin 4 → Prop) (s : State) (n : Nat)
    (full : ∃ w : List Move, w.length ≤ n ∧ ∃ r, ∀ j, H (run s w) r j)
    (j k : Fin 4) : ∃ w : List Move, w.length ≤ n ∧
      ∃ r, H (run s w) r j ∧ H (run s w) r k := by
  obtain ⟨w,l,r,f⟩ := full
  exact ⟨w,l,r,f j,f k⟩

open GlobalTemplate GlobalPalette Orbit

/-- Short orientation witnesses from enrichment24/results/positions.tsv.
Concatenate the indicated scramble and solution. Only used for legality. -/
private def orientation : Nat → List Move
  | 1 => [12,9,12,2,8,9,5,15,8,1,15,8,10,7,13,10,13,9,8,2,13,14,7,14,3,12,0,1,4,1,15,12,8,6,5,6,5,1,12,2,6,13,8,10,8,14,7,13,9,13,9,10,1] -- P26C
  | 2 => [3,5,11,0,3,13,11,8,12,8,9,0,1,4,7,5,9,5,1,10,0,11,1,4,15,6,5,15,11,6,1,15,6,11,1,15,4,1,10,7,3,13,0,6,0,3,15,6,12,14,12,6] -- P03C
  | 3 => [2,4,0,13,1,0,11,0,12,13,0,12,2,12,13,2,13,1,0,15,6,8,3,5,11,6,7,9,2,6,7,10,5,15,1,8,9,11,8,13,6,3,12,2,13,0,5,9,8] -- M10H
  | 4 => [10,5,11,1,0,12,10,13,2,4,7,1,0,9,13,8,5,2,3,4,1,15,1,0,12,5,11,15,6,5,8,2,1,6,3,6,9,15,1,8,6,10,0,4,7,11,6,11,4,7,3] -- M25H
  | 5 => [7,11,9,5,0,1,8,13,3,15,12,9,13,2,15,0,1,8,10,5,7,4,15,6,12,11,8,5,11,7,3,1,8,2,1,4,5,10,9,12,13,0,11,1,14,12,3,15,14,15,6,3] -- P25C
  | 6 => [2,1,15,0,12,2,13,2,13,2,4,9,3,8,9,13,1,5,2,5,12,8,4,0,4,7,3,14,9,8,12,10,6,0,11,8,1,7,9,0,10,11,4,7,1,8,13,1,2,0,10,9] -- M30H
  | 7 => [1,4,10,0,6,4,5,8,12,2,4,8,13,2,13,8,5,10,8,6,3,7,5,9,4,7,14,0,12,0,5,11,4,7,5,9,5,7,14,2,12,15,4,10,0,1,2,8,2,9] -- M09H
  | 8 => [8,7,2,14,12,8,14,4,10,8,3,14,12,7,11,6,11,15,0,13,2,3,13,14,7,5,14,13,3,15,0,12,11,12,5,11,7,9,10,0,1,10,14,3,12,11,14,12,11] -- M15H
  | 9 => [0,12,2,13,9,7,9,4,0,12,10,13,10,4,8,12,2,5,14,0,12,9,5,11,4,7,11,1,8,5,12,8,11,8,5,12,7,4,2,0,15,14,13,11,14,12,7,12,3,15,12] -- P12C
  | 10 => [3,13,0,10,5,8,11,10,5,0,2,14,13,1,13,8,5,8,2,7,10,6,5,2,4,7,5,1,15,3,5,2,6,10,1,2,4,7,6,11,4,9,14,11,9,5,8,9,8,5] -- M31H
  | 11 => [1,0,12,9,12,1,0,5,1,0,1,0,4,1,4,11,5,10,0,5,8,7,14,7,3,12,5,6,12,5,7,6,3,15,14,11,5,15,9,3,12,7,9,15,10,12,14,7,11,7,4,6,11] -- P04C
  | _ => []

set_option maxHeartbeats 60000000 in
set_option maxRecDepth 4096 in
private theorem orientation_legal (r : Fin 12) : legal (frame r) :=
  ⟨orientation r.val, funext ((by decide +kernel :
    ∀ (k : Fin 12) (i : Site), run solved (orientation k.val) i = frame k i) r)⟩

private def locate (r : Fin 12) (z : Nat) : Site :=
  (([36,39,42,45,48,51,54,57] : List Site).find? fun j => frame r j == z).getD 0

set_option maxHeartbeats 30000000 in
private theorem locations : ∀ (r : Fin 12) (i : Site),
    (24 ≤ i.val → i.val < 36 → frame r i < 36) ∧
    (36 ≤ i.val → 36 ≤ frame r i ∧ locate r (frame r i) = triple i) := by
  decide +kernel

private theorem rename_run (f : Nat → Nat) (s : State) (w : List Move) :
    run (f ∘ s) w = f ∘ run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (step s a)

/-- Inverse replay of an unnamed hit supplies one legal member of the
shared group, with both the centre names and the corner row determined. -/
theorem inverse_member {s : State} {w : List Move} {r : Fin 12}
    (h : Passes (run (body s) w) r) :
    Shares s (run (frame r) (undo w)) := by
  let f := fun z : Nat => if z < 36 then z else run (body s) w (locate r z)
  have eq : run (body s) w = f ∘ body (frame r) := by
    funext i
    by_cases c : i.val < 24
    · rw [← body_run]
      simp [body,c,f]
    by_cases e : i.val < 36
    · have z := (locations r i).1 (by omega) e
      rw [h.1 i (by omega) e]
      simp [body,c,f,z]
    · obtain ⟨lb,atSite⟩ := (locations r i).2 (by omega)
      simp only [Function.comp_apply,body,ite_eq_right c]
      change run (body s) w i = f (frame r i)
      simpa only [f,ite_eq_right (Nat.not_lt.mpr lb),atSite] using h.2 i (by omega)
  refine ⟨f,fun z _ u => ite_eq_left u,?_⟩
  rw [body_run,← rename_run,← eq,run_undo]

/-- A sound filter for a whole template (all members under Shares) cannot
remove even one more template after the exact unnamed test. -/
theorem template_exact (s : State) (n : Nat) :
    reachable n (body s) ↔ ∃ y, Shares s y ∧ legal y ∧ within y n := by
  rw [reachable_iff]
  constructor
  · rintro ⟨w,r,l,h⟩
    exact ⟨run (frame r) (undo w),inverse_member h,
      legal_run (orientation_legal r) _,w,l,r,(run_eq _ _ _).mpr rfl⟩
  · rintro ⟨y,shared,_,w,l,r,h⟩
    exact ⟨w,r,l,passes shared h⟩

/-- The same statement after any fixed prefix, keeping the initial
group fixed. The reverse prefix costs nothing in the remaining budget. -/
theorem prefix_template_exact (s : State) (p : List Move) (n : Nat) :
    reachable n (run (body s) p) ↔
      ∃ y, Shares s y ∧ legal y ∧ within (run y p) n := by
  rw [← body_run,template_exact]
  constructor
  · rintro ⟨y,⟨f,hf,hy⟩,ly,good⟩
    refine ⟨run y (undo p),⟨f,hf,?_⟩,legal_run ly _,?_⟩
    · rw [body_run,← rename_run,← hy,body_run,run_undo]
    · rwa [(run_eq _ y p).mpr rfl]
  · rintro ⟨y,⟨f,hf,hy⟩,ly,good⟩
    refine ⟨run y p,⟨f,hf,?_⟩,legal_run ly _,good⟩
    rw [body_run,hy,rename_run,body_run]

#print axioms prefix_template_exact
#print axioms partition_cap
end Fto.PairPruning
