import Fto.Uniform

namespace Fto.Physical.Transposed
open Algebra Uniform

theorem balancedPerm {z : Colours} (hz : balanced z) (c : Perm) :
    balanced (z ∘ c.val) := by
  have nd : (List.finRange 12).Nodup := by decide +kernel
  have mapped : ((List.finRange 12).map c.val).Nodup := by
    apply List.pairwise_map.mpr
    exact nd.imp (fun ne eq => ne (by simpa only [c.reverse] using congrArg c.inv eq))
  have perm := (List.perm_ext_iff_of_nodup mapped nd).mpr
    (fun a => ⟨fun _ => List.mem_finRange a,fun _ =>
      List.mem_map.mpr ⟨c.inv a,List.mem_finRange _,c.cancel a⟩⟩)
  have h := (perm.map z).trans hz
  rw [List.map_map] at h
  exact h

def gather (p : Plan) (d : Tip → Tip) := p.first.inv ∘ d

/-- The GPU ANDs one word at a time. A single large integer per row
is the special case with just one lane. -/
def intersection (p : Plan) (row : Colours → Nat) (y : Colours) :=
  p.more.foldl (fun bits d => bits &&& row (y ∘ gather p d)) (row y)

private theorem retain {α : Type} (ds : List α) (mask : α → Nat) (i : Nat)
    (hits : ∀ d ∈ ds, (mask d).testBit i = true)
    {bits : Nat} (start : bits.testBit i = true) :
    (ds.foldl (fun b d => b &&& mask d) bits).testBit i = true := by
  induction ds generalizing bits with
  | nil => exact start
  | cons d ds ih =>
    apply ih (fun q hq => hits q (List.mem_cons_of_mem _ hq))
    rw [Nat.testBit_and, start, hits d List.mem_cons_self]
    rfl

private theorem passed {α : Type} (ds : List α) (keep : α → Colours → Bool)
    {z : Colours} {live : List Colours}
    (h : z ∈ ds.foldl (fun ys d => ys.filter (keep d)) live) :
    z ∈ live ∧ ∀ d ∈ ds, keep d z = true := by
  induction ds generalizing live with
  | nil => exact ⟨h,by simp⟩
  | cons d ds ih =>
    obtain ⟨hit,rest⟩ := ih (live := live.filter (keep d)) h
    obtain ⟨start,first⟩ := List.mem_filter.mp hit
    refine ⟨start,fun q hq => ?_⟩
    rcases List.mem_cons.mp hq with rfl | tail
    · exact first
    · exact rest q tail

/-- Only inclusion is needed. Padding and extra set bits cannot produce
a false proof of emptiness. -/
theorem empty {t : Table} {p : Plan}
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    {ι : Type} (rows : ι → Colours → Nat) (lane : Fin 960 → ι) (bit : Fin 960 → Nat)
    (includeBit : ∀ y, balanced y → ∀ j, t.marked (y ∘ (t.fixed j).inv) = true →
      (rows (lane j) y).testBit (bit j) = true)
    (zero : ∀ y, balanced y → ∀ b, intersection p (rows b) y = 0) :
    ∀ j, sieve t p j = [] := by
  intro j
  apply List.eq_nil_iff_forall_not_mem.mpr
  intro z hz
  obtain ⟨start,all⟩ := passed p.more
    (fun d x => t.marked (x ∘ relative p (t.fixed j) d)) hz
  let y := z ∘ (t.fixed j).val
  have hy : balanced y := balancedPerm (bal z start) (t.fixed j)
  have first : (rows (lane j) y).testBit (bit j) = true := by
    apply includeBit y hy
    have eq : y ∘ (t.fixed j).inv = z := by
      funext i
      simp only [y,Function.comp_apply,Perm.cancel]
    rw [eq]
    exact t.complete z start
  have keep (d) (hd : d ∈ p.more) :
      (rows (lane j) (y ∘ gather p d)).testBit (bit j) = true := by
    obtain ⟨k,hk⟩ := valid d hd
    apply includeBit _ (hk ▸ balancedPerm hy k)
    exact all d hd
  have hit : (intersection p (rows (lane j)) y).testBit (bit j) = true :=
    retain p.more (fun d => rows (lane j) (y ∘ gather p d)) (bit j) keep first
  rw [zero y hy] at hit
  simp at hit

/-- The supplied table may use an approximate filter. For the implication
from GPU masks, use the exact failure predicate with the same failure list. -/
noncomputable def exactTable (t : Table) : Table := by
  classical
  exact { t with
    marked := fun x => decide (x ∈ t.failures)
    complete := fun _ h => decide_eq_true h }

theorem exactMarked (t : Table) (x : Colours) :
    (exactTable t).marked x = true ↔ x ∈ t.failures := by
  classical
  simp [exactTable]

/-- Thirty active words of a row with stride 32. No assumptions are
needed for the two padding words. -/
def wordOf (j : Fin 960) : Fin 30 := ⟨j.val / 32,by omega⟩

theorem words32 {t : Table} {p : Plan}
    (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (rows : Fin 30 → Colours → Nat)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (wordOf j) y).testBit (j.val % 32) = true)
    (zero : ∀ y, balanced y → ∀ b, intersection p (rows b) y = 0) :
    ∀ j, sieve (exactTable t) p j = [] := by
  apply empty (t := exactTable t) valid bal rows wordOf (fun j => j.val % 32) _ zero
  intro y hy j h
  exact includeBit y hy j ((exactMarked t _).mp h)

def wordIntersection (p : Plan) (row : Colours → UInt32) (y : Colours) :=
  p.more.foldl (fun bits d => bits &&& row (y ∘ gather p d)) (row y)

/-- AND on actual 32-bit unsigned words commutes with the abstract fold. -/
theorem wordEq (p : Plan) (row : Colours → UInt32) (y : Colours) :
    (wordIntersection p row y).toNat = intersection p (fun z => (row z).toNat) y := by
  let read := fun d => row (y ∘ gather p d)
  suffices ∀ ds : List (Tip → Tip), ∀ b : UInt32,
      (ds.foldl (fun a d => a &&& read d) b).toNat =
      ds.foldl (fun a d => a &&& (read d).toNat) b.toNat from this p.more (row y)
  intro ds
  induction ds with
  | nil => exact fun _ => rfl
  | cons d ds ih =>
    intro b
    simp only [List.foldl_cons,ih,UInt32.toNat_and]

theorem wordZero {p : Plan} {row : Colours → UInt32} {y : Colours}
    (h : wordIntersection p row y = 0) :
    intersection p (fun z => (row z).toNat) y = 0 := by
  rw [← wordEq,h]
  rfl

theorem uniform32 {t : Table} {norm : Normalizers} (cert : Uniform.Covers t norm)
    {p : Plan} (valid : ∀ d ∈ p.more, ∃ k : Perm, k.val = gather p d)
    (bal : ∀ z ∈ t.failures, balanced z)
    (rows : Fin 30 → Colours → Nat)
    (includeBit : ∀ y, balanced y → ∀ j, y ∘ (t.fixed j).inv ∈ t.failures →
      (rows (wordOf j) y).testBit (j.val % 32) = true)
    (zero : ∀ y, balanced y → ∀ b, intersection p (rows b) y = 0)
    (state : Colours → Fin 11520 → Fin 81 → State)
    (routes : ∀ d ∈ p.routes, ∀ x c e, legal (state x c e) →
      Entrance norm (state x c e) (x ∘ d ∘ t.cornerInv c)) :
    ∀ x c, ∃ d ∈ p.routes, x ∘ d ∘ t.cornerInv c ∉ t.failures ∧
      ∀ e, legal (state x c e) → within (state x c e) 32 :=
  Uniform.uniform32 (t := exactTable t) cert (words32 valid bal rows includeBit zero) state routes

end Fto.Physical.Transposed
