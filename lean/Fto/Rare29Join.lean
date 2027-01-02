import Fto.Trapezoid
import Fto.Rare29Tiles

namespace Fto.Physical.RareJoin
open Projection ProductGraph SingleSide Fibre

set_option maxHeartbeats 100000000
set_option maxRecDepth 8192

/-- Exactly the original bases needed to pass the two-sided join. -/
abbrev required := Fibre.Rare29.selected

/-- Preserve indices in the original answers. Unused entries refer to
the first retained base. The independent join check below is sufficient
even if an answer ends up using one of the repeated entries. -/
def selection : List (Fin 11) :=
  [0,0,0,0,0,0,0,0,0,1,2,3,4,0,5,6,0,0,0,7,8,0,0,0,9,10]

def padded := selection.map (fun i => required.get i)

theorem retained {t} (h : t ∈ padded) : t ∈ required := by
  unfold padded at h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
  exact List.get_mem required i

theorem small : ∀ t ∈ required, ∀ j, t.state j < 60 := by decide +kernel

open Join.JRare in
theorem compared : ∀ r ∈ Join.JRare.index.reps, ∀ e,
    Join.JRare.index.test padded r e = true := by
  change ∀ r ∈ rows, ∀ e, index.test padded r e = true
  simp only [rows, List.forall_mem_cons, List.not_mem_nil, false_implies, implies_true]
  repeat' apply And.intro
  all_goals decide +kernel

def Pair (s : State) := ∀ b, ResidualGraph.ListedBy Join.JRare.index b s

theorem bases {s} (hs : legal s) (h : Pair s) : matchesRows required s := by
  obtain ⟨t,ht,g,hg⟩ := ResidualGraph.joinedRows rareSound
    (fun t ht => small t (retained ht)) compared hs h
  exact ⟨t,retained ht,g,hg⟩

/-- An unconditional join of two deferred projections is obtained once
the eleven individual arrays of corner solutions have been checked. -/
theorem fromLanes {n : Nat} (lanes : ∀ t ∈ required, ∀ i : Fin 11520,
    within (Fibre.join t.state (corner i)) n) {s} (hs : legal s)
    (h : matchesRows required s) : within s n := by
  let stored := fun b => ∃ t ∈ required, t.state = b
  obtain ⟨t,ht,g,hg⟩ := h
  have orbit : Orbit.From stored (Symmetry.act g t.state) := by
    have lift {u : State} (hu : Orbit.From (· = t.state) u) : Orbit.From stored u := by
      induction hu with
      | start he => exact .start ⟨t,ht,he.symm⟩
      | change k _ ih => exact .change k ih
    exact lift (Symmetry.generated (small t ht) g)
  have bounded : ∀ b, stored b → ∀ i, b i < 60 := by
    rintro _ ⟨q,hq,rfl⟩
    exact small q hq
  apply Fibre.reduce table bounded _ orbit hg hs
  rintro _ ⟨q,hq,rfl⟩ _ ⟨i,rfl⟩
  exact lanes q hq i

/-- No rank table, terminal bound or external solver is used in this result. -/
theorem solved29 {s} (hs : legal s) (h : Pair s) : within s 29 :=
  fromLanes Fibre.Rare29.tile29 hs (bases hs h)

private theorem baseRun {s t : State} (h : sameBase s t) (w : List Move) :
    sameBase (run s w) (run t w) := by
  induction w generalizing s t with
  | nil => exact h
  | cons m w ih =>
    apply ih (s := step s m) (t := step t m)
    intro i hi
    have keep : ∀ m (i : Site), 24 ≤ i.val → 24 ≤ (src m i).val := by decide +kernel
    exact h _ (keep m i hi)

/-- A path in just the 36 noncorner sites proves the same bound for every
legal corner completion of the start. The intermediate representative b may
use arbitrary placeholders for the corners. -/
theorem nearby {b s : State} {w : List Move} {n : Nat}
    (hs : legal s) (hb : sameBase s b) (hit : matchesRows required (run b w))
    (hw : w.length + 29 ≤ n) : within s n := by
  obtain ⟨t,ht,a,h⟩ := hit
  have forward := baseRun hb w
  exact prepend (fromLanes Fibre.Rare29.tile29 (legal_run hs w)
    ⟨t,ht,a,fun i hi => (forward i hi).trans (h i hi)⟩) hw

/-- In particular any choice of two traced deferred slots suffices. -/
theorem both29 {d : Slot → Fin 11} {s} (hs : legal s)
    (h : ∀ b, ∃ q ∈ rareSlots, Trace ((concrete d).rep q) b s) :
    within s 29 := by
  apply solved29 hs
  intro b
  obtain ⟨q,hq,trail⟩ := h b
  obtain ⟨u,hu,ht⟩ := rareListed (ProductGraph.budget d) rareAgreement q hq
  exact ⟨u,hu,ht.chain trail⟩

end Fto.Physical.RareJoin
