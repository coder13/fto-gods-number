import Fto.Lower.GlobalTemplate

/-! Truncated ranks for early rejection in the unnamed-centre search.
The implication requires a complete projected index. The native index
and its packed bit offsets are outside this file. -/
namespace Fto.Lower.GlobalFrontier
open Orbit GlobalPalette GlobalTemplate

/-- A code discards the six low bits of the paired partition rank.
The quotient directory has 64 slots in each group. -/
def ticket (width edge rank : Nat) : Nat × Nat × Nat × Nat :=
  (edge, rank / 64 / width / 64, rank / 64 / width % 64, rank / 64 % width)

theorem same_ticket {width e f a b : Nat} :
    ticket width e a = ticket width f b ↔ e = f ∧ a / 64 = b / 64 := by
  simp only [ticket, Prod.mk.injEq]
  constructor
  · rintro ⟨rfl,hq,hs,hl⟩
    have h : a / 64 / width = b / 64 / width := by omega
    have ha := Nat.mod_add_div (a / 64) width
    have hb := Nat.mod_add_div (b / 64) width
    rw [h,hl] at ha
    exact ⟨rfl,ha.symm.trans hb⟩
  · rintro ⟨rfl,h⟩
    simp [h]

theorem alias_bound {width e f a b : Nat}
    (h : ticket width e a = ticket width f b) :
    e = f ∧ b ∈ List.range' (64 * (a / 64)) 64 := by
  obtain ⟨ef,hq⟩ := same_ticket.mp h
  exact ⟨ef,List.mem_range'_1.mpr (by omega)⟩

/-- The index may over-report. A miss rejects *every* continuation
through the later gate, simultaneously for all completions. -/
theorem skip {key : State → Nat × Nat} {width k d : Nat}
    {lookup : Nat × Nat × Nat × Nat → Prop}
    (complete : ∀ x, reachable (k+d) x → lookup (ticket width (key x).1 (key x).2))
    {base : State} {p : List Move}
    (miss : ¬ lookup (ticket width (key (run (body base) p)).1
      (key (run (body base) p)).2)) :
    ∀ s, Shares base s → ∀ q : List Move, q.length ≤ k →
      ¬ within (run s (p++q)) d :=
  prune_subtree (fun h => miss (complete _ h))

/-- The two rejected directions are precisely those on the face used
to arrive from the preceding layer. An inverse returns to the previous
layer. Repeating a turn is the same as a single inverse. -/
def otherFaces (m : Move) : List Move :=
  (List.finRange 16).filter fun a => a != m && a != inverse m

theorem count_otherFaces : ∀ m : Move, (otherFaces m).length = 14 := by
  decide +kernel

theorem outward {b : State} {m a : Move} {d : Nat} (old : reachable d b)
    (fresh : ¬ reachable (d+1) (step (step b m) a)) : a ∈ otherFaces m := by
  have ha : a ≠ m := by
    rintro rfl
    apply fresh
    rw [reachable]
    exact Or.inr ⟨a,by rw [triple_step]; exact old⟩
  have hi : a ≠ inverse m := by
    rintro rfl
    apply fresh
    rw [undo_step,reachable]
    exact Or.inl old
  simp [otherFaces,ha,hi]

/-- Each radius-ten point has a predecessor in radius nine, so
there are at most fourteen outward keys per point before deduplication. -/
theorem exits {x : State} {d : Nat}
    (now : reachable (d+1) x) (prev : ¬ reachable d x) :
    ∃ moves : List Move, moves.length = 14 ∧
      ∀ a, ¬ reachable (d+1) (step x a) → a ∈ moves := by
  rw [reachable] at now
  obtain ⟨m,hm⟩ := now.resolve_left prev
  refine ⟨otherFaces (inverse m),count_otherFaces _,?_⟩
  intro a h
  exact outward (m := inverse m) hm (by rw [undo_step]; exact h)

/-- At most 64 exact ranks per code, each accounting for at most
48 spatial images, twelve frames, 24² names and 11,520 corners.
Use oriented states here, so each fixed prefix is a bijection. -/
def maxPerCode : Nat := 64 * 48 * 12 * 576 * 11520

private theorem table_size (table : List (List State))
    (small : ∀ row ∈ table, row.length ≤ maxPerCode) :
    table.flatten.length ≤ table.length * maxPerCode := by
  induction table with
  | nil => simp
  | cons x xs ih =>
    have hx := small x (by simp)
    have hxs := ih (fun row hr => small row (by simp [hr]))
    rw [List.flatten_cons,List.length_append,List.length_cons,Nat.succ_mul]
    omega

/-- Count starts visiting a child after a fixed parent prefix. Keeping
only the last passed gate is an upper bound regardless of earlier gates. -/
theorem per_prefix (p : List Move) (visits : List State) (table : List (List State))
    (unique : visits.Nodup) (small : ∀ row ∈ table, row.length ≤ maxPerCode)
    (passed : ∀ x ∈ visits, run x p ∈ table.flatten) :
    visits.length ≤ table.length * maxPerCode := by
  have sub : visits ⊆ table.flatten.map (fun y => run y (undo p)) := by
    intro x hx
    exact List.mem_map.mpr ⟨run x p, passed x hx, run_undo x p⟩
  have h := unique.length_le_of_subset sub
  rw [List.length_map] at h
  exact Nat.le_trans h (table_size table small)

/-- One list entry for each possible child prefix, tagged with its
parent. No uniformity or independence between consecutive tests. -/
theorem total_visits (table : List (List State))
    (small : ∀ row ∈ table, row.length ≤ maxPerCode)
    (children : List (List Move × List State))
    (valid : ∀ c ∈ children, c.2.Nodup ∧ ∀ x ∈ c.2, run x c.1 ∈ table.flatten) :
    (children.map (fun c => c.2.length)).sum ≤
      children.length * (table.length * maxPerCode) := by
  induction children with
  | nil => simp
  | cons c cs ih =>
    obtain ⟨unique,passed⟩ := valid c (by simp)
    have hc := per_prefix c.1 c.2 table unique small passed
    have hcs := ih (fun z hz => valid z (by simp [hz]))
    rw [List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul]
    omega

end Fto.Lower.GlobalFrontier
