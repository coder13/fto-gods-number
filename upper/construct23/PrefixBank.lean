import ParametricFamily

/-! Physical alignment and exact counting for a fixed pre and a
    certified bank of complete target states. -/
namespace Fto.Construct23.PrefixBank
open Fto Fto.Lower.FamilyRewrite

structure Entry where
  target : State
  tail : List Move

def valid (bank : List Entry) (n : Nat) : Prop :=
  ∀ e ∈ bank, e.tail.length ≤ n ∧ goal (run e.target e.tail)

def sources (pre : List Move) (bank : List Entry) : List State :=
  bank.map fun e => run e.target (back pre)

def plan (pre : List Move) (e : Entry) := pre ++ e.tail

theorem replay (pre : List Move) (e : Entry) :
    run (run e.target (back pre)) (plan pre e) = run e.target e.tail := by
  rw [plan, run_append, restore]

theorem source_bound {bank : List Entry} {n : Nat} (h : valid bank n)
    (pre : List Move) (e : Entry) (he : e ∈ bank) :
    within (run e.target (back pre)) (pre.length + n) := by
  refine ⟨plan pre e, ?_, ?_⟩
  · rw [plan, List.length_append]
    exact Nat.add_le_add_left (h e he).1 _
  · rw [replay]
    exact (h e he).2

/-- Inverting the fixed pre is injective on complete physical states. -/
theorem inverse_prefix_injective (pre : List Move) :
    Function.Injective (fun s : State => run s (back pre)) := by
  intro s t h
  have hh := congrArg (fun x => run x pre) h
  simpa only [restore] using hh

theorem sources_nodup (pre : List Move) (bank : List Entry)
    (h : (bank.map Entry.target).Nodup) : (sources pre bank).Nodup := by
  have hh : ((bank.map Entry.target).map (fun s => run s (back pre))).Nodup := by
    apply List.pairwise_map.mpr
    exact h.imp (fun hab eq => hab (inverse_prefix_injective pre eq))
  simpa only [sources, List.map_map, Function.comp_def] using hh

theorem sources_length (pre : List Move) (bank : List Entry) :
    (sources pre bank).length = bank.length := List.length_map _

theorem sources_legal {bank : List Entry}
    (h : ∀ e ∈ bank, legal e.target) (pre : List Move) :
    ∀ s ∈ sources pre bank, legal s := by
  intro s hs
  obtain ⟨e,he,rfl⟩ := List.mem_map.mp hs
  exact legal_run (h e he) _

theorem sources_bound {bank : List Entry} {n : Nat} (h : valid bank n)
    (pre : List Move) :
    ∀ s ∈ sources pre bank, within s (pre.length + n) := by
  intro s hs
  obtain ⟨e,he,rfl⟩ := List.mem_map.mp hs
  exact source_bound h pre e he

/-- Exact physical membership is tested after the charged pre. -/
theorem mem_sources (pre : List Move) (bank : List Entry) (s : State) :
    s ∈ sources pre bank ↔ ∃ e ∈ bank, run s pre = e.target := by
  constructor
  · intro h
    obtain ⟨e,he,rfl⟩ := List.mem_map.mp h
    exact ⟨e,he,restore _ _⟩
  · rintro ⟨e,he,eq⟩
    apply List.mem_map.mpr
    refine ⟨e,he,?_⟩
    rw [← eq, cancel]

#print axioms sources_bound
#print axioms sources_nodup
#print axioms mem_sources
end Fto.Construct23.PrefixBank
