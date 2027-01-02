import GuardCoreOrbit

/-! A physical transport criterion for the native slice-6 unseamed fiber.
    The B-word supply is explicit. No assertion that every compatible
    centre pattern has such a supply is made. -/
namespace Fto.Construct23.WeakSliceFiber
open Fto Fto.Construct23.ElevenBlocks Fto.Construct23.ArrivalUnion
open Fto.Construct23.CheckerSideSwap

set_option maxRecDepth 100000
set_option maxHeartbeats 0

def pull : List Move → Site → Site
  | [], i => i
  | m :: w, i => src m (pull w i)

theorem read_pull (s : State) (w : List Move) (i : Site) :
    run s w i = s (pull w i) := by
  induction w generalizing s i with
  | nil => rfl
  | cons m w ih => exact ih (step s m) i

theorem pull_append (u v : List Move) (i : Site) :
    pull (u ++ v) i = pull u (pull v i) := by
  induction u generalizing i with
  | nil => rfl
  | cons m u ih => exact congrArg (src m) (ih i)

def head : List Move := [8,10,5,8]
def tail : List Move := [9]
def controlMid : List Move := [3,12,11,12,3,12,11,12]

def slot (j : Fin 12) : Site :=
  Fin.ofNat 60 (([45,46,47,48,49,50,54,55,56,57,58,59] : List Nat).getD j.val 0)

-- Literal selected side 0, representative 6 of the frozen native manifest.
def color (j : Fin 12) : Nat :=
  ([39,39,39,40,40,42,40,43,43,43,42,42] : List Nat).getD j.val 0

def state (mid : List Move) : State := run (frame 1) (head ++ mid ++ tail)
def inSlice (s : State) : Prop := ∀ j, s (slot j) = color j

theorem control_slice : inSlice (state controlMid) := by
  unfold inSlice
  decide +kernel

theorem control_onB : ∀ m ∈ controlMid, onB m := by decide +kernel

/-- Charge the fixed entrance and exit, and the full B diameter. -/
theorem covered (mid : List Move) (hb : ∀ m ∈ mid, onB m) :
    legal (state mid) ∧ within (state mid) 16 := by
  obtain ⟨v,_,hv,he⟩ := eleven_native mid hb
  have eq : run (frame 1) (head ++ v ++ tail) = state mid := by
    unfold state
    simp only [run_append]
    rw [he _ (bounded_run _ (frame_bounded 1) head)]
  refine ⟨legal_run (Fto.Construct23.SymmetryLegalTransfer.goal_legal
    (frame_goal 1)) _, back (head ++ v ++ tail), ?_, ?_⟩
  · rw [back_length]
    simp only [List.length_append]
    have : head.length = 4 := rfl
    have : tail.length = 1 := rfl
    omega
  · rw [← eq, ArrivalUnion.undo]
    exact frame_goal _

/-- Equality of the middle pullback on the twelve relevant sites is
    sufficient even when colours repeat. It is checked before the exit. -/
theorem slice_of_pull (mid : List Move)
    (h : ∀ j, pull mid (pull tail (slot j)) = pull controlMid (pull tail (slot j))) :
    inSlice (state mid) := by
  intro j
  have hc := control_slice j
  change run (frame 1) (head ++ (controlMid ++ tail)) (slot j) = color j at hc
  change run (frame 1) (head ++ (mid ++ tail)) (slot j) = color j
  rw [read_pull, pull_append, pull_append, h j]
  rw [read_pull, pull_append, pull_append] at hc
  exact hc

/-- Reusable indexed family. The only supply obligations are B membership,
    physical pullback alignment and injectivity of the middle endpoint.
    The fixed exit is injective by the physical inverse law. -/
theorem family {X : Type} (xs : List X) (hn : xs.Nodup) (mid : X → List Move)
    (hb : ∀ x, ∀ m ∈ mid x, onB m)
    (hp : ∀ x j, pull (mid x) (pull tail (slot j)) =
      pull controlMid (pull tail (slot j)))
    (hi : Function.Injective (fun x => run (run (frame 1) head) (mid x))) :
    ((xs.map (fun x => state (mid x))).Nodup ∧
      (xs.map (fun x => state (mid x))).length = xs.length) ∧
      ∀ s ∈ xs.map (fun x => state (mid x)), legal s ∧ inSlice s ∧ within s 16 := by
  have inj : Function.Injective (fun x => state (mid x)) := by
    intro x y eq
    apply hi
    have e := congrArg (fun s => run s (back tail)) eq
    unfold state at e
    simp only [run_append, ArrivalUnion.undo] at e
    exact e
  refine ⟨⟨GuardCoreOrbit.distinct_images xs _ hn inj, by simp⟩, ?_⟩
  intro s hs
  obtain ⟨x,_,rfl⟩ := List.mem_map.mp hs
  exact ⟨(covered _ (hb x)).1, slice_of_pull _ (hp x), (covered _ (hb x)).2⟩

-- The first exported native slice-6 word, with its full physical state.
def nativeSample : State := fun i =>
  ([2,6,0,4,0,3,1,4,4,1,7,2,3,5,7,1,2,7,5,6,5,3,0,6,32,30,28,33,34,27,35,24,31,26,25,29,41,41,41,38,38,38,37,37,37,39,39,39,40,40,42,36,36,36,40,43,43,43,42,42] : List Nat).getD i.val 0

theorem control_replay : state controlMid = nativeSample := by
  funext i
  have h : ∀ j : Site, state controlMid j = nativeSample j := by decide +kernel
  exact h i

#print axioms covered
#print axioms family
#print axioms control_replay
end Fto.Construct23.WeakSliceFiber
