import PricedTripleBound
import B03SegmentSupply
import ShortRunGenerator

/-! Link the forced short triple to physical, charged board keys. -/
namespace Fto.Construct23.PricedTripleRoute
open Fto Fto.Construct23.B03SegmentSupply
open Fto.Construct23.PricedTripleBound Fto.Construct23.MultiRunRecognition
open Fto.Construct23.ShortRunGenerator

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

private theorem board_side (b : Bool) (m : Move) (h : board m = b) :
    onSide b m := by
  apply (mem_alphabet b m).1
  have hh : ∀ b : Bool, ∀ m : Move, board m = b → m ∈ alphabet b := by
    decide +kernel
  exact hh b m h

private theorem proper_tail (p q : List Segment) (h : proper (p ++ q)) : proper q := by
  induction p with
  | nil => exact h
  | cons a p ih => exact ih h.2.2.2

private theorem proper_positive (p : List Segment) (h : proper p) :
    ∀ x ∈ p, 0 < x.2.length := by
  induction p with
  | nil => simp
  | cons a p ih =>
    intro x hx
    rcases List.mem_cons.mp hx with rfl | hx
    · have hn : x.2.length ≠ 0 := fun he => h.1 (List.eq_nil_of_length_eq_zero he)
      omega
    · exact ih h.2.2.2 x hx

private theorem flatten_length (p : List Segment) :
    (flatten p).length = (p.map (fun x => x.2.length)).sum := by
  induction p with
  | nil => rfl
  | cons a p ih =>
    change (a.2 ++ flatten p).length = _
    simp only [List.length_append, List.map_cons, List.sum_cons, ih]

/-- The raw, cost-coupled triple bank. It retains the actual three words;
    no quotient by seams or shortest-action claim is assumed. -/
def bank (a b c : Bool) : List (List Move × List Move × List Move) :=
  (sideWords a 5).flatMap fun u => (sideWords b 2).flatMap fun v =>
    ((sideWords c 5).filter (fun w => u.length + w.length ≤ 5)).map
      (fun w => (u,v,w))

private theorem bank_complete (a b c : Segment) (h : proper [a,b,c])
    (hb : b.2.length ≤ 2) (hac : a.2.length + c.2.length ≤ 5) :
    (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1 := by
  have ha : ∀ m ∈ a.2, onSide a.1 m := fun m hm => board_side _ _ (h.2.1 m hm)
  have hb' : ∀ m ∈ b.2, onSide b.1 m := fun m hm => board_side _ _ (h.2.2.2.2.1 m hm)
  have hc : ∀ m ∈ c.2, onSide c.1 m :=
    fun m hm => board_side _ _ ((show proper [c] from h.2.2.2.2.2.2).2.1 m hm)
  apply List.mem_flatMap.mpr
  refine ⟨a.2,(mem_sideWords _ _ _).2 ⟨by omega,ha⟩,?_⟩
  apply List.mem_flatMap.mpr
  refine ⟨b.2,(mem_sideWords _ _ _).2 ⟨hb,hb'⟩,?_⟩
  apply List.mem_map.mpr
  refine ⟨c.2,List.mem_filter.mpr ⟨(mem_sideWords _ _ _).2 ⟨by omega,hc⟩,?_⟩,rfl⟩
  simpa using hac

private theorem triple_keys {s : State} (hs : legal s) (a b c : Segment)
    (h : proper [a,b,c]) :
    keys [a.1,b.1,c.1] s (run s (a.2 ++ b.2 ++ c.2))
      (a.2.length + b.2.length + c.2.length) := by
  apply (keys_iff _ hs _).2
  have ha : ∀ m ∈ a.2, onSide a.1 m := fun m hm => board_side _ _ (h.2.1 m hm)
  have hb : ∀ m ∈ b.2, onSide b.1 m :=
    fun m hm => board_side _ _ (h.2.2.2.2.1 m hm)
  have ht : proper [c] := h.2.2.2.2.2.2
  have hc : ∀ m ∈ c.2, onSide c.1 m :=
    fun m hm => board_side _ _ (ht.2.1 m hm)
  refine ⟨a.2,a.2.length,b.2.length+c.2.length,ha,by omega,by omega,?_⟩
  refine ⟨b.2,b.2.length,c.2.length,hb,by omega,by omega,?_⟩
  refine ⟨c.2,c.2.length,0,hc,by omega,by omega,?_⟩
  simp only [run_append]
  rfl

/-- Every legal route displayed as at least twelve nonempty board runs has
    an affordable physical triple. The remaining words retain their actual
    charges; this theorem does not supply routes to arbitrary targets. -/
theorem forced_keys {s : State} (hs : legal s) (p : List Segment)
    (hp : proper p) (hn : 12 ≤ p.length) (hc : (flatten p).length ≤ 23) :
    ∃ pre a b c post, p = pre ++ a :: b :: c :: post ∧
      b.2.length ≤ 2 ∧ a.2.length + c.2.length ≤ 5 ∧
      (flatten pre).length + (a.2 ++ b.2 ++ c.2).length + (flatten post).length ≤ 23 ∧
      (a.2,b.2,c.2) ∈ bank a.1 b.1 c.1 ∧
      keys [a.1,b.1,c.1] (run s (flatten pre))
        (run (run s (flatten pre)) (a.2 ++ b.2 ++ c.2))
        (a.2.length + b.2.length + c.2.length) := by
  obtain ⟨pre,a,b,c,post,he,hb,hac⟩ := forced_objects (fun x : Segment => x.2.length)
    p hn (by simpa only [flatten_length] using hc) (proper_positive p hp)
  have ht : proper (a :: b :: c :: post) := proper_tail pre _ (he ▸ hp)
  have ht' : proper [a,b,c] := by
    have hbt : proper (b :: c :: post) := ht.2.2.2
    have hct : proper (c :: post) := hbt.2.2.2
    exact ⟨ht.1,ht.2.1,ht.2.2.1,hbt.1,hbt.2.1,hbt.2.2.1,
      hct.1,hct.2.1,by simp,True.intro⟩
  have hcost : (flatten pre).length + (a.2 ++ b.2 ++ c.2).length +
      (flatten post).length ≤ 23 := by
    rw [he] at hc
    simpa only [flatten, List.flatMap_append, List.flatMap_cons,
      List.length_append, Nat.add_assoc] using hc
  exact ⟨pre,a,b,c,post,he,hb,hac,hcost,bank_complete a b c ht' hb hac,
    triple_keys (legal_run hs _) a b c ht'⟩

#print axioms forced_keys
end Fto.Construct23.PricedTripleRoute
