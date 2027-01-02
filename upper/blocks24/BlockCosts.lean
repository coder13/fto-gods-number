import Fto.Lower.Normal

/-! The normal form in the counters puts the A face before its opposite B.
The selected pair, colour names, capacities, and native counts are external. -/
namespace Fto.BlockCosts
open Fto.Lower

def isA (x : Move) : Bool := [0,1,2,5].contains (face x)
def bad (a b : Move) : Bool :=
  match face a, face b with
  | 7, 0 | 6, 1 | 3, 2 | 4, 5 => true
  | _, _ => false

def ordered (w : List Move) : Prop := ∀ p a b q, w = p ++ a :: b :: q →
  face a ≠ face b ∧ bad a b = false

private def disorder : List Move → Nat
  | [] => 0
  | x :: xs => (if isA x then 0 else xs.length) + disorder xs

private theorem badSides : ∀ a b, bad a b = true →
    isA a = false ∧ isA b = true := by decide +kernel

set_option maxHeartbeats 5000000 in
private theorem swapSites : ∀ a b, bad a b = true →
    ∀ i, src a (src b i) = src b (src a i) := by decide +kernel

private theorem better (p : List Move) (a b : Move) (q : List Move) (h : bad a b = true) :
    disorder (p ++ b :: a :: q) < disorder (p ++ a :: b :: q) := by
  obtain ⟨ha,hb⟩ := badSides a b h
  induction p with
  | nil => simp [disorder,ha,hb]
  | cons m p ih =>
    simp only [List.cons_append,disorder,List.length_append,List.length_cons]
    omega

/-- A shortest representative exists in the order used by the counters. -/
theorem orderWord (s : State) (w : List Move) :
    ∃ v, run s v = run s w ∧ ordered v ∧
      ∀ u, run s u = run s w → v.length ≤ u.length := by
  let P := fun n => ∃ v : List Move, v.length = n ∧ run s v = run s w
  obtain ⟨n,⟨u,ul,ue⟩,least⟩ := minimum (P := P) (n := w.length) ⟨w,rfl,rfl⟩
  let Q := fun k => ∃ v : List Move, disorder v = k ∧ v.length = n ∧ run s v = run s w
  obtain ⟨k,⟨v,vk,vl,ve⟩,best⟩ := minimum (P := Q) (n := disorder u) ⟨u,rfl,ul,ue⟩
  refine ⟨v,ve,?_,fun z h => vl ▸ least _ ⟨z,rfl,h⟩⟩
  intro p a b q e
  subst v
  rw [run_append] at ve
  change run (step (step (run s p) a) b) q = run s w at ve
  constructor
  · intro same
    have cases : b = a ∨ b = inverse a :=
      (by decide +kernel : ∀ x y, face x = face y → y = x ∨ y = inverse x) a b same
    rcases cases with rfl | rfl
    · have square : ∀ t : State, step (step t b) b = step t (inverse b) := by
        intro t
        have h := undo_step (step (step t b) b) b
        rw [triple_step] at h
        exact h.symm
      rw [square] at ve
      have l := least _ ⟨p ++ inverse b :: q,rfl,by rw [run_append]; exact ve⟩
      simp only [List.length_append,List.length_cons] at l vl
      omega
    · rw [undo_step] at ve
      have l := least _ ⟨p ++ q,rfl,by rw [run_append]; exact ve⟩
      simp only [List.length_append,List.length_cons] at l vl
      omega
  · cases h : bad a b with
    | false => rfl
    | true =>
      have eq : step (step (run s p) a) b = step (step (run s p) b) a :=
        funext fun i => congrArg (run s p) (swapSites a b h i)
      rw [eq] at ve
      have l := best _ ⟨p ++ b :: a :: q,rfl,by simpa using vl,by rw [run_append]; exact ve⟩
      exact False.elim ((Nat.not_lt_of_ge l) (vk ▸ better p a b q h))

/-- At most six A choices after B, and also after another A. -/
theorem sixChoices : ∀ a : Move,
    ((List.finRange 16).filter (fun b => isA b && face a != face b && !bad a b)).length = 6 := by
  decide +kernel

/-- A colour relabelling, even a non-injective one, commutes with every path.
The kept labels may include a cyclic renaming of either marked edge triple. -/
theorem projectRun (ρ : Nat → Nat) (s : State) (w : List Move) :
    ρ ∘ run s w = run (ρ ∘ s) w := by
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact ih (step s m)

theorem transport {ρ σ : Nat → Nat} {s t : State}
    (h : ρ ∘ s = σ ∘ t) (w : List Move) : ρ ∘ run s w = σ ∘ run t w := by
  rw [projectRun,projectRun,h]

/-- If a block is closed under A, a shortest exit suffix is empty or begins on B. -/
theorem exitB {B : State → Prop} (stable : ∀ s m, B s → isA m = true → B (step s m))
    (s : State) (hs : B s) (m : Move) (w : List Move)
    (minimal : ∀ t u, B t → run t u = run s (m::w) → (m::w).length ≤ u.length) :
    isA m = false := by
  cases h : isA m with
  | false => rfl
  | true =>
    have impossible := minimal (step s m) w (stable s m hs h) rfl
    simp at impossible
    omega

def total : Nat := 31408133379194880000000

/-- Counting with overlap allowed, for either checkerboard. -/
theorem notEnough {α : Type} {n : Nat} (xs ys zs : List α)
    (nd : xs.Nodup) (size : xs.length = total)
    (left : ys.length ≤ n) (right : zs.length ≤ n) (cap : 2*n < total) :
    ¬ xs ⊆ ys ++ zs := by
  intro h
  have le := nd.length_le_of_subset h
  rw [List.length_append,size] at le
  omega

-- Given the external upper counts for prefix lengths 23 down through 8,
-- compute the variable split across suffix lengths 0 through k.
def suffix : List Nat := [1,8,96,1248,16128,208512,2695680,34850304,450551808,5824825344,75304525824,973552214016,12586280878080,162717997105152,2103651335798784,27196431994847232]
def proper : List Nat := [7946061742080000,7946061742080000,7946061742080000,7946061742080000,7946061742080000,1511066575058112,150709875286320,15168645667176,1514791086072,146843101752,13374650544,1088168688,77341968,10133536,1977199,873747]
def paired : List Nat := [1236197376000,1236197376000,1236197376000,1236197376000,1236197376000,1236197376000,1236197376000,1236197376000,1236197376000,118290544224,9269086680,538872792,9588144,1936792,1038055,774435]
def joint : List Nat := [8599633920000,8599633920000,8599633920000,8599633920000,8599633920000,8599633920000,8599633920000,8599633920000,8599633920000,1337630946680,103763204100,6150393092,20544908,3253136,1189539,790635]
def capacity (p : List Nat) (k : Nat) : Nat :=
  ((List.zipWith (· * ·) p suffix).take (k+1)).sum

set_option maxRecDepth 4096 in
theorem arithmetic :
    2 * capacity proper 14 < total ∧
    capacity paired 15 < total ∧
    capacity joint 14 < total ∧
    2 * 2046199 * 4912740463086369 < total ∧
    216753912153993 < 3240 * 20 * 11520 * 369600 := by decide +kernel

-- Additional conditional check. The pure route mass and the per-edge
-- suffix counts are supplied externally. Each triple has weight at most 4.
def edgeWords : List Nat := [2058,68976,1440096,25261038,400514862,5972371446,85440476010]
def singleUse : List Nat := [55167,9513,1371,297,39,9,2]
def added (k : Nat) :=
  k * 2 * (List.zipWith (· * ·) edgeWords singleUse).sum + k * k * 4116

theorem stress (pure need : Nat) (hp : pure ≤ 1220956409839306)
    (hn : 1251790848000000 ≤ need) :
    pure + 4 * added 15 < need ∧
    pure + 4 * 5517153897648 + 8765822570102 ≤ need := by
  have h : added 15 = 7514970233940 := by decide +kernel
  rw [h]
  omega
end Fto.BlockCosts
#print axioms Fto.BlockCosts.stress
#print axioms Fto.BlockCosts.arithmetic
#print axioms Fto.BlockCosts.orderWord
#print axioms Fto.BlockCosts.sixChoices
#print axioms Fto.BlockCosts.transport
#print axioms Fto.BlockCosts.exitB
#print axioms Fto.BlockCosts.notEnough
