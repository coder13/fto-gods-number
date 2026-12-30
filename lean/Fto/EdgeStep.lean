import Fto.ConcreteGraph

namespace Fto.Physical.ProductGraph
open Projection SingleSide

def edgeNext (q : Slot) (m : Move) (i : E) : Slot :=
  pack (CentreGraph.dest (CentreGraph.code (row q) m)) i

def edgeAfter (q : Slot) (m : Move) : State :=
  transform (CentreGraph.word (CentreGraph.sym (CentreGraph.code (row q) m)))
    (step (EdgeCodec.state (col q)) m)

theorem edgeNext_row (q m i) :
    row (edgeNext q m i) = CentreGraph.dest (CentreGraph.code (row q) m) := by
  apply Fin.ext
  unfold edgeNext row pack
  simp only
  omega

theorem edgeNext_col (q m i) : col (edgeNext q m i) = i := by
  apply Fin.ext
  unfold col edgeNext pack
  simp only
  omega

private theorem fixedSide (k : Gen) : exchange (gen k) false = false :=
  (by decide +kernel : ∀ k, exchange (gen k) false = false) k

private theorem relatedWord (w : List Gen) (s : State) :
    Related (false,s) (false,transform w s) := by
  induction w with
  | nil => exact .refl _
  | cons k w ih =>
    have h := Related.frame (gen k) false (transform w s)
    rw [fixedSide] at h
    exact ih.trans h

private theorem transportSites (p : Site → Prop)
    (stablePos : ∀ (k : Gen) j, p j → p (Orbit.pos (gen k) j))
    (w : List Gen) {s t : State} (h : ∀ j, p j → s j = t j) :
    ∀ j, p j → transform w s j = transform w t j := by
  induction w with
  | nil => exact h
  | cons k _ ih => exact fun j hj => congrArg (Orbit.col (gen k)) (ih _ (stablePos k j hj))

/-- The concrete centre check fixes both the successor row and the word
used to transport the edge coordinate into that row's frame. -/
theorem edgeStep (d : Slot → Fin 11) (q : Slot) (m : Move) (i : E)
    (h : Match (EdgeCodec.state i) (edgeAfter q m)) :
    canon (false,step ((concrete d).rep q) m) = (concrete d).atSlot (edgeNext q m i) := by
  let w := CentreGraph.word (CentreGraph.sym (CentreGraph.code (row q) m))
  let s := step ((concrete d).rep q) m
  have disjoint : ∀ j, centre false j → ¬edge j := by decide +kernel
  have hc := CentreGraph.sound (CentreGraph.verified (row q) m)
  have ct : sameCentre false (transform w (step (CentreGraph.state (row q)) m))
      (transform w s) := by
    apply transportSites (centre false) (fun k j hj =>
      (frames (gen k) false j).2.mpr (by rw [fixedSide]; exact hj))
    exact fun j hj => (ite_eq_right (disjoint _ ((stable false m j).2 hj))).symm
  have et : ∀ j, edge j → edgeAfter q m j = transform w s j := by
    apply transportSites edge (fun k j => (frames (gen k) false j).1.mpr)
    exact fun j hj => (ite_eq_left ((stable false m j).1 hj)).symm
  unfold Graph.atSlot edgeNext concrete classifier
  rw [atPair]
  apply sameClass.mpr
  refine (relatedWord w s).trans (.symm (.raw ?_))
  obtain ⟨a,ha⟩ := h
  refine ⟨fun j hj => ?_,a,fun j hj => ?_⟩
  · rw [combine, ite_eq_right (disjoint j hj)]
    exact (hc j hj).trans (ct j hj)
  · rw [combine, ite_eq_left hj, ← et j hj]
    exact ha j hj

end Fto.Physical.ProductGraph
