import PartitionTransport
import MultiheadAny

/-! A single symbolic repair for every state with the specified colour triple.
    The colour condition is the only hypothesis on the three sites. -/
namespace Fto.Construct23.Symbolic72
open Fto Fto.Algebra Fto.Construct23.CheckerSideSwap
open Fto.Construct23.ElevenBlocks Fto.Construct23.MultiheadBlocks
set_option maxRecDepth 30000
set_option maxHeartbeats 1000000000

def rep (i : Site) : Site := if i.val = 43 ∨ i.val = 51 then 41 else i

def mark : State := PartitionTransport.marked rep

def d : List Shift := [0,7,0,3,4]

theorem d_moves : d.map bmove = ([3,14,3,6,11] : List Move) := by decide +kernel

/-- A marked-site identity transfers to arbitrary colours by substitution. -/
theorem bridge (x : State) (h₁ : x 41 = x 43) (h₂ : x 41 = x 51) :
    run (run x [7,2]) (d.map bmove) = run x [3,7,2] := by
  have symbolic : run (run mark [7,2]) [3,14,3,6,11] = run mark [3,7,2] := by
    funext i
    have check : ∀ i : Site, run (run mark [7,2]) [3,14,3,6,11] i =
        run mark [3,7,2] i := by decide +kernel
    exact check i
  have agree : ∀ i, x i = x (rep i) := by
    intro i
    by_cases h : i.val = 43 ∨ i.val = 51
    · have hi : i = 43 ∨ i = 51 := h.imp Fin.ext Fin.ext
      rcases hi with rfl | rfl
      · change x 43 = x 41
        exact h₁.symm
      · change x 51 = x 41
        exact h₂.symm
    · simp [rep, h]
  rw [d_moves]
  rw [← run_append]
  exact PartitionTransport.transport rep x agree [7,2,3,14,3,6,11] [3,7,2]
    (by
      change run mark ([7,2] ++ [3,14,3,6,11]) = run mark [3,7,2]
      rw [run_append]
      exact symbolic)

def words : List (List Shift) := [
  [7,2,1,4,5,7,0,5,0],
  [6,1,3,5,0,7,1,3],
  [2,3,5,0,3,2,4,7],
  [1,2,7,5,2,0,1,6],
  [7,5,3,4,5,7,1,2,0],
  [7,1,2,7,6,4,3,6,0],
  [5,0,2,0,5,2,0,2],
  [3,0,1,6,5,3,2,3,1],
  [1,6,0,6,0,1,6,0],
  [7,2,7,5,6,5,7,0,1],
  [7,1,6,7,1,7,1,6],
  [1,3,0,6,5,2,3,2,3],
  [1,4,6,5,7,6,1,3],
  [6,5,7,5,6,4,3,1],
  [5,7,5,2,7,5,7,2],
  [5,7,0,5,2,3,5,2],
  [2,5,7,5,4,2,3],
  [1,7,2,0,1,3,2,0],
  [0,2,7,0,2,0,7,2],
  [1,4,3,1,3,4,1,7],
  [1,0,2,0,3,5,6,1],
  [2,1,4,3,6,4,1,0],
  [1,4,3,6,5,7,6,3],
  [7,5,4,6,7,5,0,6],
  [6,1,2,4,7,5,7,6],
  [6,4,3,4,6,3,0,6,0],
  [1,6,1,3,6,1,3,0,6],
  [0,6,3,6,0,3,6,1],
  [2,5,4,7,2,4,2,0],
  [0,1,0,3,6,5,6,3],
  [3,2,4,5,3,4,2,1,0],
  [4,5,2,4,6,7,6]
]

theorem size : words.length = 32 := by decide +kernel

theorem checks : ∀ i : Fin 32,
    let p := Shell.tails[i.val]'(by rw [Shell.tail_size]; exact i.isLt)
    let z := words[i.val]'(by rw [size]; exact i.isLt)
    z.length ≤ 9 ∧ (∀ j : Tip, cWord (d ++ z) j = Shell.perm p.1 j) ∧
      eWord (d ++ z) = p.2 := by
  decide +kernel

/-- Every exceptional action has a shared, at-most-nine-turn correction. -/
theorem correction (p : Shell.Index × Edge) (hp : p ∈ Shell.tails) :
    ∃ z : List Shift, z.length ≤ 9 ∧ cWord (d ++ z) = Shell.perm p.1 ∧
      eWord (d ++ z) = p.2 := by
  obtain ⟨i,hi,he⟩ := List.getElem_of_mem hp
  have hi' : i < 32 := by simpa only [Shell.tail_size] using hi
  have h := checks ⟨i,hi'⟩
  dsimp only at h
  rw [he] at h
  exact ⟨_,h.1,funext h.2.1,h.2.2⟩

/-- The same table works for every arrival, including repeated colours. -/
theorem covered (r : Fin 12) (head : List Move) (hc : head.length ≤ 11)
    (h₁ : run (frame r) head 41 = run (frame r) head 43)
    (h₂ : run (frame r) head 41 = run (frame r) head 51)
    (w : List Move) (hw : ∀ m ∈ w, onB m) :
    within (run (run (run (frame r) head) [7,2]) w) 23 := by
  obtain ⟨u,hu⟩ := lift_word w hw
  rw [← hu]
  let x := run (frame r) head
  let y := run x [7,2]
  have hy : bounded y := bounded_run _ (bounded_run _ (frame_bounded r) head) [7,2]
  change within (run y (u.map bmove)) 23
  rcases Shell.sparse HA.valid u with ht | ⟨v,hv,hcv,hev⟩
  · obtain ⟨p,hp,hcu,heu⟩ := ht
    obtain ⟨z,hz,hcz,hez⟩ := correction p hp
    have eq := same_run (hcz.trans hcu.symm) (hez.trans heu.symm) y hy
    apply forward (frame_goal r) (head ++ [3,7,2] ++ z.map bmove)
    · simp only [List.length_append, List.length_cons, List.length_nil, List.length_map]
      omega
    · rw [run_append, run_append, ← bridge x h₁ h₂, ← run_append,
          ← List.map_append, eq]
  · apply forward (frame_goal r) (head ++ [7,2] ++ v.map bmove)
    · simp only [List.length_append, List.length_cons, List.length_nil, List.length_map]
      omega
    · rw [run_append, run_append, same_run hcv hev y hy]

#print axioms covered
end Fto.Construct23.Symbolic72
