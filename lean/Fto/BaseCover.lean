import Fto.TileList
import Fto.CornerTable
import Fto.Symmetry
import Fto.Slots

namespace Fto.Fibre

set_option maxHeartbeats 6000000

private theorem small : ∀ t ∈ tiles, ∀ j, t.state j < 60 := by
  decide +kernel

private theorem boundedBase : ∀ b, selected b → ∀ j, b j < 60 := by
  rintro _ ⟨t,ht,rfl⟩
  exact small t ht

/-- Membership depends only on the 12 edges and 24 centres. The corner sites
    of the stored base are placeholders and need not describe a legal state. -/
def matchesRows (ts : List Tile) (s : State) : Prop :=
  ∃ t ∈ ts, ∃ a : Symmetry.Index, sameBase s (Symmetry.act a t.state)

def matchesBase := matchesRows tiles

/-- Every legal corner completion is covered. No enumeration of cases by
    the external program is assumed for this implication. -/
theorem allCorners {s : State} (hs : legal s) (h : matchesBase s) : within s 32 := by
  obtain ⟨t,ht,a,hb⟩ := h
  have hgen : Orbit.From selected (Symmetry.act a t.state) := by
    have lift {v : State} (hv : Orbit.From (· = t.state) v) : Orbit.From selected v := by
      induction hv with
      | start he => exact .start ⟨t,ht,he.symm⟩
      | change k _ ih => exact .change k ih
    exact lift (Symmetry.generated (small t ht) a)
  apply reduce table boundedBase _ hgen hb hs
  rintro b h _ ⟨i,rfl⟩
  exact complete b h i

/-- Compare the phase-one exceptions using just edge and centre sites.
    The table map, entrance test and two finish hypotheses remain open. -/
theorem ten {a : Atlas} (r : Slots.Map a) (hd : a.descent)
    (filter : ∀ s, legal s → ¬ Slots.entrance r Direct.ten s → matchesBase s)
    (base : ∀ j, Slots.covers (r.target j) 23)
    (finish : ∀ j, Direct.ten j → Slots.covers (r.target j) 22) : upper 32 :=
  Slots.reduce32 r hd Direct.ten (P := fun s => legal s ∧ matchesBase s)
    (fun _ h => allCorners h.1 h.2)
    (fun s hs h => .start ⟨hs,filter s hs h⟩) base finish
end Fto.Fibre
