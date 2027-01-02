import Fto.LabelChoice

namespace Fto.LiftWidth
open CornerTail

def dot : List Nat → List Nat → Nat
  | a :: as, b :: bs => a * b + dot as bs
  | _, _ => 0

abbrev Desc (xs : List Nat) := xs.Pairwise (· ≥ ·)

private theorem exchange {u v a b : Nat} (h : u ≥ v) (k : b ≥ a) :
    u * a + v * b ≤ u * b + v * a := by
  have t := Nat.mul_le_mul_left (u - v) k
  have x : v + (u - v) = u := Nat.add_sub_of_le h
  have y := congrArg (· * a) x
  have z := congrArg (· * b) x
  rw [Nat.add_mul] at y z
  omega

-- Move a maximal cut to the first lift, without changing the order
-- of the other cuts. Adjacent swaps only increase the scalar product.
private theorem bubble (pre post ws : List Nat) (b : Nat) (sw : Desc ws)
    (maximal : ∀ a ∈ pre, b ≥ a) :
    dot ws (pre ++ b :: post) ≤ dot ws (b :: (pre ++ post)) := by
  induction pre generalizing ws with
  | nil => simp
  | cons a pre ih =>
    have ba := maximal a (by simp)
    cases ws with
    | nil => simp [dot]
    | cons u ws =>
      obtain ⟨top,sorted⟩ := List.pairwise_cons.mp sw
      have k := ih ws sorted (fun v hv => maximal v (List.mem_cons_of_mem _ hv))
      rw [List.cons_append, List.cons_append, dot, dot]
      apply Nat.le_trans (Nat.add_le_add_left k _)
      cases ws with
      | nil => simpa [dot] using Nat.mul_le_mul_left u ba
      | cons v vs =>
        have h := exchange (top v (by simp)) ba
        simp only [dot]
        omega

theorem worstPairing {ws cuts ts : List Nat} (sw : Desc ws)
    (st : Desc ts) (p : cuts.Perm ts) : dot ws cuts ≤ dot ws ts := by
  induction ts generalizing ws cuts with
  | nil =>
    have h := p.length_eq
    simp at h
    subst cuts
    exact Nat.le_refl _
  | cons t ts ih =>
    have hit := p.mem_iff.mpr (List.mem_cons_self (a := t) (l := ts))
    obtain ⟨pre, post, rfl⟩ := List.mem_iff_append.mp hit
    have pt : (pre ++ post).Perm ts := (List.perm_middle.symm.trans p).cons_inv
    obtain ⟨top,rest⟩ := List.pairwise_cons.mp st
    apply Nat.le_trans (bubble pre post ws t sw
      (fun a ha => top a (pt.mem_iff.mp (List.mem_append_left post ha))))
    cases ws with
    | nil => exact Nat.le_refl _
    | cons u us =>
      simp only [dot]
      exact Nat.add_le_add_left (ih (List.pairwise_cons.mp sw).2 rest pt) _

-- One target lift has a cutoff and a list of remaining corner counts,
-- one count per physical opposite-centre assignment.
structure Lift where
  cut : Nat
  counts : List Nat

def Lift.tail (z : Lift) := excess z.cut z.counts

-- A partial search is enough for this charge when the current peak has
-- fallen below the cutoff. Later searches may delete or reorder bases.
theorem stopBelowCut {early late : List Nat} {peak t : Nat}
    (bounded : ∀ x ∈ early, x ≤ peak) (small : peak ≤ t)
    (further : Transport late early) :
    excess t early = 0 ∧ excess t late = 0 := by
  have h : excess t early = 0 := by
    clear further
    induction early with
    | nil => simp [excess]
    | cons x xs ih =>
      have hx := Nat.sub_eq_zero_of_le (Nat.le_trans (bounded x (by simp)) small)
      have rest := ih (fun y hy => bounded y (List.mem_cons_of_mem _ hy))
      simpa [excess, hx] using rest
  exact ⟨h, Nat.eq_zero_of_le_zero (h ▸ further.mono t)⟩

theorem shape14Early {early late : List Nat} (peak : ∀ x ∈ early, x ≤ 95)
    (further : Transport late early) :
    (excess 172 early = 0 ∧ excess 172 late = 0) ∧
    (excess 191 early = 0 ∧ excess 191 late = 0) :=
  ⟨stopBelowCut peak (by decide) further, stopBelowCut peak (by decide) further⟩

abbrev widths (xs : List (List Nat)) := xs.map List.length
abbrev weight (xs : List (List Nat)) := (xs.map List.sum).sum

inductive Along : List (List Nat) → List Lift → Prop
  | nil : Along [] []
  | step {x xs z zs} : Transport x z.counts → Along xs zs → Along (x :: xs) (z :: zs)

theorem Along.clipRows {xs zs} (p : Along xs zs) :
    weight xs ≤ dot (widths xs) (zs.map Lift.cut) + (zs.map Lift.tail).sum := by
  induction p with
  | nil => simp [weight, widths, dot]
  | @step x xs z zs h _ ih =>
    have a := clip x z.cut
    have b := h.mono z.cut
    rw [Nat.mul_comm] at a
    simp only [weight, widths, List.map_cons, List.sum_cons, dot, Lift.tail] at ih ⊢
    omega

private theorem permSum {xs ys : List Nat} (p : xs.Perm ys) : xs.sum = ys.sum := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap _ _ _ => simp [Nat.add_left_comm]
  | trans _ _ a b => exact a.trans b

-- Each projected start can use any of the raw projections of a reachable
-- label. A different transport is allowed for each one. Sort the source
-- widths once. The target cut multiset is common to all of them.
structure Table where
  cuts : List Nat
  sorted : Desc cuts
  src : Nat → List (List Nat)
  order : ∀ x, Desc (widths (src x))
  dim : ∀ x, (widths (src x)).length = cuts.length
  reaches : Nat → Nat → Bool
  dst : Nat → List (List Lift)
  route : ∀ x j, reaches x j = true → ∀ ys ∈ dst j, ∃ zs,
    List.Perm zs ys ∧ (zs.map Lift.cut).Perm cuts ∧ Along (src x) zs

namespace Table
variable (a : Table)

def plan : LabelChoice.Plan where
  reaches := a.reaches
  source x := weight (a.src x) - dot (widths (a.src x)) a.cuts
  targets j := (a.dst j).map fun ys => (ys.map Lift.tail).sum
  transport := by
    intro x j h n hn
    obtain ⟨ys, hy, rfl⟩ := List.mem_map.mp hn
    obtain ⟨zs, py, pc, pr⟩ := a.route x j h ys hy
    have s := pr.clipRows
    rw [permSum (py.map Lift.tail)] at s
    have q := worstPairing (a.order x) a.sorted pc
    omega

def totals : List Nat → List Nat
  | [] => List.replicate a.cuts.length 0
  | x :: xs => List.zipWith (· + ·) (widths (a.src x)) (totals xs)

def load (xs : List Nat) := (xs.map fun x => weight (a.src x)).sum

private theorem dotSum (x y t : List Nat) (hx : x.length = t.length)
    (hy : y.length = t.length) :
    dot (List.zipWith (· + ·) x y) t = dot x t + dot y t := by
  induction t generalizing x y with
  | nil => simp at hx hy; simp [hx, hy, dot]
  | cons a t ih =>
    cases x with
    | nil => simp at hx
    | cons b x =>
      cases y with
      | nil => simp at hy
      | cons c y =>
        simp at hx hy
        simp only [List.zipWith, dot, Nat.add_mul, ih _ _ hx hy]
        omega

private theorem dimTotals (xs : List Nat) : (a.totals xs).length = a.cuts.length := by
  induction xs with
  | nil => simp [totals]
  | cons x xs ih => simp [totals, a.dim x, ih]

theorem limit (xs : List Nat) :
    a.load xs ≤ dot (a.totals xs) a.cuts + a.plan.bill xs := by
  induction xs with
  | nil => simp [load]
  | cons x xs ih =>
    rw [totals, dotSum _ _ _ (a.dim x) (a.dimTotals xs)]
    have h : a.plan.bill (x :: xs) = weight (a.src x) - dot (widths (a.src x)) a.cuts
        + a.plan.bill xs := rfl
    rw [h]
    simp only [load, List.map_cons, List.sum_cons] at ih ⊢
    omega

end Table

-- The measured number of starts removed at each step can be checked
-- without listing a variable for each intermediate list. The 288 scale
-- makes the charge integral for all the label sizes in the census.
structure Entry where
  label : Nat
  copies : Nat
  tail : Nat
  assigned : Nat

inductive Schedule (a : LabelChoice.Plan) : List Nat → List Entry → Prop
  | done : Schedule a [] []
  | step {xs r rest} :
      288 / r.copies * r.copies = 288 →
      a.total r.label r.copies r.tail →
      xs.length = (a.unassigned r.label xs).length + r.assigned →
      Schedule a (a.unassigned r.label xs) rest →
      Schedule a xs (r :: rest)

def cost : List Entry → Nat
  | [] => 0
  | r :: rs => 288 / r.copies * (12 * r.tail * r.assigned) + cost rs

theorem Schedule.limit {a xs rs} (h : Schedule a xs rs) : 288 * a.bill xs ≤ cost rs := by
  induction h with
  | done => simp [LabelChoice.Plan.bill, cost]
  | @step xs r rest div total n _ ih =>
    have b := a.step total (xs := xs) rfl
    rw [n, Nat.mul_add (12 * r.tail)] at b
    have c : r.copies * a.bill xs ≤
        r.copies * a.bill (a.unassigned r.label xs) + 12 * r.tail * r.assigned := by omega
    have d := Nat.mul_le_mul_left (288 / r.copies) c
    rw [Nat.mul_add, ← Nat.mul_assoc, ← Nat.mul_assoc _ r.copies, div] at d
    rw [cost]
    omega

theorem Table.scheduled (a : Table) {xs rs} (h : Schedule a.plan xs rs) :
    288 * a.load xs ≤ 288 * dot (a.totals xs) a.cuts + cost rs := by
  have e := a.limit xs
  have b := h.limit
  omega

end Fto.LiftWidth

#print axioms Fto.LiftWidth.worstPairing
#print axioms Fto.LiftWidth.shape14Early
#print axioms Fto.LiftWidth.Table.limit
#print axioms Fto.LiftWidth.Table.scheduled
