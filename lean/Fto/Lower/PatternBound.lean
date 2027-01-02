import Fto.Model

/-! A projection table gives a lower bound when it respects every move and
the goal frames. The table's distance inequality remains a separate obligation.
-/
namespace Fto.Lower.PatternBound
open Fto

variable {α β : Type}

def walk (next : α → Move → α) (x : α) (w : List Move) : α :=
  w.foldl next x

theorem project_run (p : State → α) (next : α → Move → α)
    (comm : ∀ s m, p (step s m) = next (p s) m) (s : State) (w : List Move) :
    p (run s w) = walk next (p s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change p (run (step s m) w) = walk next (next (p s) m) w
    rw [← comm s m]
    exact ih (step s m)

theorem bound (p : State → α) (next : α → Move → α) (g : α → Prop)
    (d : α → Nat) (comm : ∀ s m, p (step s m) = next (p s) m)
    (goalMap : ∀ s, goal s → g (p s))
    (table : ∀ x w, g (walk next x w) → d x ≤ w.length)
    {s : State} {n : Nat} (h : within s n) : d (p s) ≤ n := by
  obtain ⟨w,hw,hg⟩ := h
  have t : g (walk next (p s) w) := by
    rw [← project_run p next comm]
    exact goalMap _ hg
  exact Nat.le_trans (table _ _ t) hw

theorem exclude (p : State → α) (next : α → Move → α) (g : α → Prop)
    (d : α → Nat) (comm : ∀ s m, p (step s m) = next (p s) m)
    (goalMap : ∀ s, goal s → g (p s))
    (table : ∀ x w, g (walk next x w) → d x ≤ w.length)
    (s : State) (n : Nat) (large : n < d (p s)) : ¬ within s n := by
  intro h
  exact Nat.not_lt_of_ge (bound p next g d comm goalMap table h) large

def cost (c : Move → Nat) (w : List Move) := (w.map c).sum

theorem split_cost (a b : Move → Nat) (split : ∀ m, a m + b m = 1)
    (w : List Move) : cost a w + cost b w = w.length := by
  induction w with
  | nil => rfl
  | cons m w ih =>
    simp only [cost, List.map_cons, List.sum_cons, List.length_cons] at *
    have h := split m
    omega

theorem additive_bound (p : State → α) (q : State → β)
    (a b : Move → Nat) (split : ∀ m, a m + b m = 1)
    (da : α → Nat) (db : β → Nat)
    (ha : ∀ s w, goal (run s w) → da (p s) ≤ cost a w)
    (hb : ∀ s w, goal (run s w) → db (q s) ≤ cost b w)
    {s : State} {n : Nat} (h : within s n) : da (p s) + db (q s) ≤ n := by
  obtain ⟨w,hw,hg⟩ := h
  have x := ha s w hg
  have y := hb s w hg
  have z := split_cost a b split w
  omega

/-! The coupled corner/edge/colour projection used by the native probe.
The native table's numeric indexing and distance values still need linkage. -/
def zone (i : Site) : Nat :=
  if i.val < 24 then 0 else if i.val < 36 then 1
  else if i.val < 45 || (51 ≤ i.val && i.val < 54) then 2 else 3

theorem src_zone : ∀ m i, zone (src m i) = zone i := by decide +kernel

def mark (s : State) (i : Site) : Nat :=
  if zone i = 0 then s i
  else if zone i = 1 then (if s i = 24 then 1 else 0)
  else if zone i = 2 then (if s i = 36 then 1 else 0) else 0

theorem mark_step (s : State) (m : Move) :
    mark (step s m) = step (mark s) m := by
  funext i
  simp only [mark, step, src_zone]
  rfl

theorem mark_run (s : State) (w : List Move) :
    mark (run s w) = run (mark s) w :=
  project_run mark step mark_step s w

theorem mark_path_bound (d : State → Nat)
    (zero : ∀ s, goal s → d (mark s) = 0)
    (slope : ∀ x m, d x ≤ d (step x m) + 1)
    (s : State) (w : List Move) (hg : goal (run s w)) :
    d (mark s) ≤ w.length := by
  induction w generalizing s with
  | nil => simpa using Nat.le_of_eq (zero s hg)
  | cons m w ih =>
    have h := ih (step s m) hg
    have t := slope (mark s) m
    rw [← mark_step] at t
    simp only [List.length_cons]
    omega

theorem mark_within_bound (d : State → Nat)
    (zero : ∀ s, goal s → d (mark s) = 0)
    (slope : ∀ x m, d x ≤ d (step x m) + 1)
    {s : State} {n : Nat} (h : within s n) : d (mark s) ≤ n := by
  obtain ⟨w,hw,hg⟩ := h
  exact Nat.le_trans (mark_path_bound d zero slope s w hg) hw

end Fto.Lower.PatternBound
