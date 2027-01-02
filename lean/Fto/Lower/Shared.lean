import Fto.Lower.Search

/-!
Share suffix results across prefixes and families. A cache entry is a set of
corner keys in the coordinates of the meeting point. Even when two prefixes
reach the same body their corner actions can differ, so a hit must be
transported separately through each prefix. No previous face is stored.
-/
namespace Fto.Lower.Shared
open Orbit

/-- One row can overestimate the keys and cover a larger radius than needed. -/
def Row (d : Nat) (b : State) (keys : State → Prop) : Prop :=
  ∀ s, body s = b → within s d → keys (corners s)

/-- A normal search rooted with an empty history is reusable at any prefix
reaching b. The gate used to build it need not be the gate of the caller. -/
theorem of_tree {pass : Gate} {keys : State → Prop} {d : Nat} {b : State}
    (safe : Safe pass) (checked : Tree pass keys d b []) : Row d b keys :=
  fun _ hb h => tree_complete safe checked ((batch_iff hb d).mp h)

/-- A second source of rows is a single reverse enumeration. Index each
visited full state by its body and insert its corners. Include all depths.
Normalization is on the reverse path, independently of the forward path. -/
def ReverseTable (d : Nat) (table : State → State → Prop) : Prop :=
  ∀ (r : Fin 12) (v : List Move), v.length ≤ d → normal v →
    table (body (run (frame r) v)) (corners (run (frame r) v))

theorem of_reverse {d : Nat} {table : State → State → Prop}
    (checked : ReverseTable d table) (b : State) : Row d b (table b) := by
  rintro s rfl ⟨w,l,r,e⟩
  obtain ⟨v,lv,ev,nv⟩ := normalize (frame r) (undo w)
  have eq := ev.trans ((run_eq _ _ _).mp e).symm
  rw [← eq]
  exact checked r v (by rw [undo_length] at lv; omega) nv

/-- This proof is independent of both the gate and the prefix ordering.
It is enough to account for every suffix, including the empty one. -/
private theorem all_suffixes {pass : Gate} {out : State → Prop}
    {d : Nat} {b : State} {p : List Move}
    (hits : ∀ (w : List Move) (r : Fin 12), w.length ≤ d →
      run b w = body (frame r) → out (key r (p ++ w))) :
    Tree pass out d b p := by
  induction d generalizing b p with
  | zero =>
    intro _ r e
    simpa using hits [] r (Nat.le_refl 0) e
  | succ d ih =>
    intro _
    constructor
    · intro r e
      simpa using hits [] r (Nat.zero_le _) e
    · intro m _
      apply ih
      intro w r le eq
      simpa using hits (m :: w) r (Nat.succ_le_succ le) eq

/-- End a forward branch by checking just the row at its meeting body.
In particular this discharges a Tree obligation at a shard boundary.
A row with no keys terminates the branch with no further checks. -/
theorem graft {pass : Gate} {out keys : State → Prop}
    {d radius : Nat} {b : State} {p : List Move}
    (row : Row radius b keys) (le : d ≤ radius)
    (emit : ∀ k, keys k → out (run k (undo p))) :
    Tree pass out d b p := by
  apply all_suffixes
  intro w r l e
  let s := run (frame r) (undo w)
  have hb : body s = b := by
    unfold s
    rw [body_run]
    exact ((run_eq _ _ _).mp e).symm
  have h : within s radius :=
    ⟨w,Nat.le_trans l le,r,(run_eq s _ w).mpr rfl⟩
  have hit := emit _ (row s hb h)
  simpa only [s,corners_run,key,undo,List.reverse_append,List.map_append,run_append] using hit

/-- Deduplicated reverse layers need only local checks. The next layer
retains the frames and covers one move from the preceding layer. No
provenance or multiplicity is required, even for extra entries. -/
theorem extend {d : Nat} {prev next : State → State → Prop}
    (rows : ∀ b, Row d b (prev b))
    (base : ∀ r, next (body (frame r)) (corners (frame r)))
    (edge : ∀ b k, prev b k → ∀ m, next (step b m) (step k m))
    (b : State) : Row (d+1) b (next b) := by
  rintro s rfl ⟨w,l,r,e⟩
  cases w with
  | nil =>
    change s = frame r at e
    rw [e]
    exact base r
  | cons m w =>
    have tail : within (step s m) d := ⟨w,Nat.le_of_succ_le_succ l,r,e⟩
    have hit := edge _ _ (rows _ _ rfl tail) (inverse m)
    simpa only [body_step,corners_step,undo_step] using hit

/-- Finite lookup interface. The index may use buckets, including collisions,
provided that no required entry is lost. -/
theorem join {pass : Gate} {out : State → Bool}
    {d radius : Nat} {b : State} {p : List Move} {bucket : List State}
    (row : Row radius b (· ∈ bucket)) (le : d ≤ radius)
    (checked : bucket.all (fun k => out (run k (undo p))) = true) :
    Tree pass (fun k => out k = true) d b p :=
  graft row le (List.all_eq_true.mp checked)

#print axioms of_tree
#print axioms of_reverse
#print axioms graft
#print axioms extend
#print axioms join
end Fto.Lower.Shared

namespace Fto.Lower.Shared.Example
open Orbit

private def layer : List State :=
  (List.finRange 12).flatMap fun r =>
    frame r :: (List.finRange 16).map (step (frame r))

private def bucket (b : State) :=
  (layer.filter fun s => b 24 == s 24 &&
    (List.finRange 60).all fun i => b i == body s i).map corners

private theorem member (s : State) (h : s ∈ layer) : corners s ∈ bucket (body s) := by
  exact List.mem_map.mpr ⟨s,List.mem_filter.mpr ⟨h,by
    have e : body s 24 = s 24 := rfl
    simp [e]⟩,rfl⟩

private theorem checked (b : State) : Row 1 b (· ∈ bucket b) := by
  apply of_reverse (table := fun b k => k ∈ bucket b)
  intro r v l _
  apply member
  refine List.mem_flatMap.mpr ⟨r,List.mem_finRange r,?_⟩
  cases v with
  | nil => exact List.mem_cons_self
  | cons m v =>
    have : v = [] := List.eq_nil_of_length_eq_zero (by simp at l; simp [l])
    subst v
    exact List.mem_cons.mpr (.inr (List.mem_map.mpr ⟨m,List.mem_finRange m,rfl⟩))

set_option maxHeartbeats 10000000 in
/-- Split the three-turn example at depth one. The same 204 reverse
entries supply all sixteen lookups. The root must be checked separately. -/
theorem split_example : ¬ within (run solved [0,2,1]) 2 := by
  let b := body (run solved [0,2,1])
  let out := fun (_ : State) => false
  have root : ∀ r, b 24 ≠ body (frame r) 24 ∨ b 25 ≠ body (frame r) 25 := by
    decide +kernel
  have lookup : ∀ m : Move,
      (bucket (step b m)).all (fun k => out (run k (undo [m]))) = true := by
    decide +kernel
  have tree : Tree (fun _ _ => True) (fun k => out k = true) 2 b [] := by
    intro _
    constructor
    · intro r e
      exact False.elim ((root r).elim (fun h => h (congrFun e 24)) (fun h => h (congrFun e 25)))
    · intro m _
      exact join (out := out) (checked _) (Nat.le_refl 1) (lookup m)
  intro h
  exact Bool.false_ne_true (tree_complete (fun _ _ => trivial) tree ((batch_iff rfl 2).mp h))

#print axioms split_example
end Fto.Lower.Shared.Example
