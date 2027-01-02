import ProjectedHead
import Fto.Lower.Normal

/-! Capacity of the fixed-frame, fixed-selector full-B-orbit architecture.
    Heads are arbitrary physical words; no projected fit is assumed. -/
namespace Fto.Construct23.ProjectedCapacity
open Fto Fto.Lower Fto.Construct23.ProjectedHead
open Fto.Construct23.ArrivalUnion Fto.Construct23.BOrbitForest
open Fto.Construct23.FullBPhysical (index index_injective)

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

def chain : Move → List Move → Prop
  | _, [] => True
  | a, b :: w => face a ≠ face b ∧ chain b w

private theorem normal_chain (a : Move) (w : List Move) :
    normal (a :: w) → chain a w := by
  induction w generalizing a with
  | nil => intro _; exact True.intro
  | cons b w ih =>
    intro h
    have hab := h [] a b w rfl
    have hn : normal (b :: w) := by
      intro p c d q he
      exact h (a :: p) c d q (by simp [he])
    exact ⟨(by simpa [allow] using (Bool.and_eq_true_iff.mp hab).1), ih b hn⟩

private def next (a : Move) := (List.finRange 16).filter (fun b => face b != face a)

private theorem next_bound : ∀ a : Move, (next a).length ≤ 14 := by
  decide +kernel

private def tails : Nat → Move → List (List Move)
  | 0, _ => [[]]
  | n+1, a => [] :: ((next a).flatMap fun b => (tails n b).map (b :: ·))

def words : Nat → List (List Move)
  | 0 => [[]]
  | n+1 => [] :: ((List.finRange 16).flatMap fun b => (tails n b).map (b :: ·))

private theorem tails_complete (n : Nat) (a : Move) (w : List Move)
    (hl : w.length ≤ n) (hc : chain a w) : w ∈ tails n a := by
  induction n generalizing a w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [tails]
  | succ n ih =>
    cases w with
    | nil => simp [tails]
    | cons b w =>
      obtain ⟨hn,ht⟩ := hc
      have hb : b ∈ next a := by
        apply List.mem_filter.mpr
        exact ⟨List.mem_finRange _, by simp [Ne.symm hn]⟩
      apply List.mem_cons_of_mem
      exact List.mem_flatMap.mpr ⟨b,hb,List.mem_map.mpr
        ⟨w,ih b w (by simp at hl; omega) ht,rfl⟩⟩

theorem words_complete (n : Nat) (w : List Move)
    (hl : w.length ≤ n) (hn : normal w) : w ∈ words n := by
  cases n with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    subst w
    simp [words]
  | succ n =>
    cases w with
    | nil => simp [words]
    | cons b w =>
      exact List.mem_cons_of_mem _ (List.mem_flatMap.mpr ⟨b,List.mem_finRange _,
        List.mem_map.mpr ⟨w,tails_complete n b w (by simp at hl; omega)
          (normal_chain b w hn),rfl⟩⟩)

def growth : Nat → Nat
  | 0 => 1
  | n+1 => 1 + 14 * growth n

private theorem flat_bound {α β : Type} (xs : List α) (f : α → List β) (k : Nat)
    (h : ∀ x ∈ xs, (f x).length ≤ k) : (xs.flatMap f).length ≤ xs.length * k := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hx := h x (by simp)
    have ht := ih (fun y hy => h y (by simp [hy]))
    simp only [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

private theorem tails_bound (n : Nat) (a : Move) : (tails n a).length ≤ growth n := by
  induction n generalizing a with
  | zero => simp [tails, growth]
  | succ n ih =>
    have h := flat_bound (next a) (fun b => (tails n b).map (b :: ·))
      (growth n) (by intro b _; simpa using ih b)
    have hm := Nat.mul_le_mul_right (growth n) (next_bound a)
    simp only [tails, List.length_cons, growth]
    omega

theorem words_bound (n : Nat) : (words (n+1)).length ≤ 1 + 16 * growth n := by
  have h := flat_bound (List.finRange 16) (fun b => (tails n b).map (b :: ·))
    (growth n) (by intro b _; simpa using tails_bound n b)
  have h' : ((List.finRange 16).flatMap
      (fun b => (tails n b).map (b :: ·))).length ≤ 16 * growth n := by
    simpa using h
  simpa [words, Nat.add_comm] using Nat.add_le_add_left h' 1


private noncomputable def images (v : List Move) : List State :=
  (List.finRange 933120).map (fun i => Symmetry.act selector (run (atKey frame (index i)) v))

private theorem images_length (v : List Move) : (images v).length = 933120 := by
  simp [images]

/-- An upper bound on the number of literal states in the union of all
    accepted heads of length at most ten, each followed by a full B orbit.
    Normalization is applied at the actual anchor and preserves its endpoint. -/
theorem capacity (xs : List State) (nd : xs.Nodup)
    (covered : ∀ t ∈ xs, ∃ w : List Move, w.length ≤ 10 ∧
      ∃ z : Shell.Index × Fto.Algebra.Edge, ProjectedHead.point w z = t) :
    xs.length ≤ (1 + 16 * growth 9) * 933120 := by
  let pool := (words 10).flatMap images
  have sub : xs ⊆ pool := by
    intro t ht
    obtain ⟨w,hw,z,hz⟩ := covered t ht
    obtain ⟨v,hv,he,hn⟩ := normalize (atKey frame z) (back w)
    have vl : v.length ≤ 10 := by rw [back_length] at hv; omega
    apply List.mem_flatMap.mpr
    refine ⟨v,words_complete 10 v vl hn, ?_⟩
    unfold images
    apply List.mem_map.mpr
    obtain ⟨i,hi⟩ := BOrbitForest.index_surj z
    refine ⟨i,List.mem_finRange _,?_⟩
    rw [hi]
    exact (congrArg (Symmetry.act ProjectedHead.selector) he).trans hz
  have hlen := nd.length_le_of_subset sub
  have hp := flat_bound (words 10) images 933120
    (by intro w _; exact Nat.le_of_eq (images_length w))
  have hw : (words 10).length ≤ 1 + 16 * growth 9 := words_bound 9
  calc
    xs.length ≤ ((words 10).flatMap images).length := hlen
    _ ≤ (words 10).length * 933120 := hp
    _ ≤ (1 + 16 * growth 9) * 933120 := Nat.mul_le_mul_right _ hw


theorem capacity_value : (1 + 16 * growth 9) * 933120 = 332196066032037120 := by
  decide

/-- Comparison with the stated fixed-frame size of a named slice.
    The physical cardinality of that slice is a separate inventory premise. -/
theorem capacity_below_slice : (1 + 16 * growth 9) * 933120 < 1019744590233600000 := by
  decide

#print axioms capacity
end Fto.Construct23.ProjectedCapacity
