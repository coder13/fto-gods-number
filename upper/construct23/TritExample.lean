import TritPropagation

/-! A small physical instance of the ownership and propagation bridge.
    The second block uses a nine-turn corner loop. -/
namespace Fto.Construct23.TritExample
open Fto
open TritOwnership

def loop : List Move := [0, 3, 0, 2, 8, 11, 0, 10, 0]
def other : State := run solved loop
def point (k : Fin 2) : State := if k = 0 then solved else other
def key (s : State) : Fin 2 := if s 0 = solved 0 then 0 else 1

private theorem loop_edge : ∀ i : Site, Projection.edge i → other i = solved i := by
  decide +kernel
private theorem edge_inj : ∀ i j : Site, Projection.edge i → Projection.edge j →
    solved i = solved j → i = j := by decide +kernel
private theorem other_key : key other = 1 := by decide +kernel
private theorem solved_key : key solved = 0 := by decide +kernel

def instanceRows : Slices (Fin 2) where
  blocks := [0, 1]
  unique := by decide
  base := solved
  slice := fun _ k => [point k]
  key := key
  common := by
    intro t k hk s hs
    have eq : s = point k := List.mem_singleton.mp hs
    subst s
    by_cases h : k = 0
    · subst k
      exact ⟨fun _ _ => rfl, solved_key⟩
    · have h' : k = 1 := Fin.ext (by have := k.isLt; have := Fin.val_ne_of_ne h; omega)
      subst k
      exact ⟨loop_edge, other_key⟩
  distinct := by
    intro t k hk
    simp
  base_inj := edge_inj

private theorem solved_goal : goal solved := by
  refine ⟨0, ?_⟩
  funext i
  have h : ∀ j : Site, solved j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i

private theorem start : within solved 0 := ⟨[], by decide, solved_goal⟩

theorem point_cost (k : Fin 2) : within (point k) 9 := by
  by_cases h : k = 0
  · subst k
    exact weaken start (by decide)
  · have h' := within_run start loop
    have hl : loop.length = 9 := rfl
    simpa only [point, h, ite_false, other, Nat.zero_add, hl] using h'

theorem trit_cost (t : Fin 81) (k : Fin 2) :
    within (run (point k) (word t)) 13 := by
  exact weaken (within_run (point_cost k) (word t)) (by have := word_length t; omega)

theorem rows_cost : ∀ t k, k ∈ instanceRows.blocks → ∀ s ∈ instanceRows.slice t k,
    within (run s (word t)) 13 := by
  intro t k hk s hs
  have h : s = point k := List.mem_singleton.mp hs
  subst s
  exact trit_cost t k

theorem count : (instanceRows.all (List.finRange 81)).length = 162 := by
  rw [Slices.all_count]
  decide +kernel

theorem distinct_and_solved :
    (instanceRows.all (List.finRange 81)).Nodup ∧
    (∀ s ∈ instanceRows.all (List.finRange 81), within s 13) :=
  ⟨instanceRows.all81_nd, instanceRows.all_covered_at _ 13 rows_cost⟩

theorem point_legal (k : Fin 2) : legal (point k) := by
  by_cases h : k = 0
  · simp only [point, h, ↓reduceIte]
    exact ⟨[], rfl⟩
  · simp only [point, h, ↓reduceIte]
    exact legal_run (show legal solved from ⟨[], rfl⟩) loop

theorem shifted_example (t : Fin 81) (w : List Move) :
    OrbitMaximum.NativeEdge.geometry.row
      (OrbitMaximum.NativeEdge.read (run (run solved (word t)) w))
      (13 + w.length) 2 := by
  have hl : ∀ s ∈ instanceRows.shiftedLayer t w, legal s := by
    intro s hs
    obtain ⟨v, hv, rfl⟩ := List.mem_map.mp hs
    obtain ⟨k, hk, hv⟩ := List.mem_flatMap.mp hv
    change v ∈ [run (point k) (word t)] at hv
    have he := List.mem_singleton.mp hv
    subst v
    exact legal_run (legal_run (point_legal k) (word t)) w
  have hc : ∀ k, k ∈ instanceRows.blocks → ∀ s ∈ instanceRows.slice t k,
      within (run s (word t)) 13 := by
    intro k hk s hs
    exact rows_cost t k hk s hs
  have h := TritPropagation.shifted_row instanceRows t w 13 hc hl
  have size : (instanceRows.layer t).length = 2 := by
    rw [Slices.layer_count]
    rfl
  have base_eq : instanceRows.base = solved := rfl
  simpa only [size, base_eq] using h

#print axioms distinct_and_solved
end Fto.Construct23.TritExample
