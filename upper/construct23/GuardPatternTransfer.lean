import Guard220Layers

/-! Transfer a selected side-partition entry using its physical pullback.
    Equality patterns allow repeated colors. -/
namespace Fto.Construct23.GuardPatternTransfer
open Fto

def pull : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (pull w i)

theorem read_pull (s : State) (w : List Move) (i : Site) :
    run s w i = s (pull w i) := by
  induction w generalizing s i with
  | nil => rfl
  | cons m w ih => exact ih (step s m) i

def pattern {n : Nat} (slot : Fin n → Site) (p : Fin n → Nat) (s : State) : Prop :=
  ∀ i j, (s (slot i) = s (slot j) ↔ p i = p j)

/-- A checked pullback on sites and equality classes transports the whole
    partition, without assuming distinct colors for individual sites. -/
theorem pattern_run {n : Nat} (slot : Fin n → Site)
    (p q : Fin n → Nat) (s : State) (w : List Move) (f : Fin n → Fin n)
    (hf : ∀ i, pull w (slot i) = slot (f i))
    (hp : ∀ i j, (p (f i) = p (f j) ↔ q i = q j))
    (hs : pattern slot p s) : pattern slot q (run s w) := by
  intro i j
  rw [read_pull, read_pull, hf, hf]
  exact (hs _ _).trans (hp _ _)

def slot (i : Fin 12) : Site :=
  Fin.ofNat 60 (([45,46,47,48,49,50,54,55,56,57,58,59] : List Nat).getD i.val 0)

def source (i : Fin 12) : Nat :=
  ([0,1,1,2,2,3,1,2,3,0,0,3] : List Nat).getD i.val 0

def target (i : Fin 12) : Nat :=
  ([0,0,1,0,2,2,3,1,3,1,2,3] : List Nat).getD i.val 0

def pullIndex (i : Fin 12) : Fin 12 :=
  Fin.ofNat 12 (([1,6,4,2,9,10,5,3,8,7,0,11] : List Nat).getD i.val 0)

/-- One concrete side-0 selected partition (native index 472), reached
    by the two-turn word [0,1]. This is an alignment control, not a
    21-turn solution of the target partition. -/
theorem control (s : State) (hs : pattern slot source s) :
    pattern slot target (run s [0,1]) := by
  apply pattern_run slot source target s [0,1] pullIndex
  · decide +kernel
  · decide +kernel
  · exact hs

theorem control_entry (s : State) (hs : pattern slot source s) :
    Guard220Layers.near 2 (pattern slot target) s :=
  ⟨[0,1],by decide,control s hs⟩

#print axioms control_entry
#print axioms pattern_run
#print axioms control
end Fto.Construct23.GuardPatternTransfer
