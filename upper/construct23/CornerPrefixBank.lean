import FixedBodyCriterion
import PrefixBank

/-! A fixed-frame solved-body corner bank used after a charged physical
    alignment. Missing entries and over-budget entries remain obligations. -/
namespace Fto.Construct23.CornerPrefixBank
open Fto Fto.Fibre Fto.Construct23.FixedBodyCriterion

def target (i : Fin 11520) : State := join solved (corner i)

structure Bank where
  word : Fin 11520 → Option (List Move)
  replay : ∀ i w, word i = some w → goal (run (target i) w)

/-- An entry is usable only at the remaining budget. -/
def usable (b : Bank) (i : Fin 11520) (n : Nat) : Prop :=
  ∃ w, b.word i = some w ∧ w.length ≤ n

theorem aligned {x : State} (pre : List Move) (i : Fin 11520)
    (b : Bank) {n : Nat} (hit : usable b i n)
    (eq : run x pre = target i) (cost : pre.length + n ≤ 23) :
    within x 23 := by
  obtain ⟨w,hw,hn⟩ := hit
  refine ⟨pre ++ w, ?_, ?_⟩
  · rw [List.length_append]
    omega
  · rw [run_append, eq]
    exact b.replay i w hw

/-- It suffices to align the entire base and identify the actual corner
    index. A color-only or corner-only match is insufficient. -/
theorem aligned_parts {x : State} (pre : List Move) (i : Fin 11520)
    (b : Bank) {n : Nat} (hit : usable b i n)
    (base : sameBase (run x pre) solved)
    (tip : sameCorners (run x pre) (corner i))
    (cost : pre.length + n ≤ 23) : within x 23 := by
  apply aligned pre i b hit _ cost
  exact reconstruct base tip

/-- If a legal state reaches the solved base, its physical corner index
    exists. The only remaining test is whether its actual bank entry fits. -/
theorem aligned_legal {x : State} (hx : legal x) (pre : List Move)
    (base : sameBase (run x pre) solved)
    (b : Bank) {n : Nat} (cost : pre.length + n ≤ 23)
    (entries : ∀ i, legal (target i) → usable b i n) : within x 23 := by
  have hy := legal_run hx pre
  obtain ⟨i,hi⟩ := Fto.Lower.LegalCornerIndex.legal_index hy
  have eq : run x pre = target i := reconstruct base hi
  apply aligned pre i b (entries i (eq ▸ hy)) eq cost

#print axioms aligned
#print axioms aligned_parts
#print axioms aligned_legal
end Fto.Construct23.CornerPrefixBank
