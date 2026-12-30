import Fto.ReturnPair
import Fto.MarkedCount
import Fto.ReturnShort

namespace Fto.Physical.KeyBatch
open Algebra Sliced Coverage

namespace Triple

def selected (t : Triple) :=
  ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).map
    (fun i => t.main.entry i.val)

theorem selectedSize (t : Triple) :
    t.selected.length = Sparse.markedBytes t.combined := by
  rw [selected,List.length_map]
  exact Sparse.markedBytesEq t.combined

theorem selectedSub (ts : List Triple) :
    (ts.flatMap selected).Sublist ((ts.map main).flatMap Page.entries) := by
  induction ts with
  | nil => exact List.Sublist.refl []
  | cons t ts ih =>
    simp only [List.flatMap_cons,List.map_cons]
    apply List.Sublist.append _ ih
    exact List.filter_sublist.map _

theorem allSelected {ts : List Triple} (ok : ts.all Triple.direct = true)
    (primary : (ts.map Triple.main).all (fun p => p.goodAt 12) = true)
    {x : Entry} (h : x ∈ ts.flatMap selected) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 := by
  obtain ⟨t,ht,h⟩ := List.mem_flatMap.mp h
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
  have hit := bne_iff_ne.mp (List.mem_filter.mp hi).2
  exact directShift (List.all_eq_true.mp ok t ht)
    (List.all_eq_true.mp primary t.main (List.mem_map_of_mem ht)) i hit a

theorem anyTail {p : Page} (ok : p.goodAt 12 = true) (i : Fin p.count) (a : Block)
    (bad : ¬ within (run (keyState p.ring (p.key i)) (turns a)) 22) :
    ∃ u ∈ Shell.tails, Multi.AtShift (Sparse.reference p i) u
      (run (keyState p.ring (p.key i)) (turns a)) := by
  simp only [Page.goodAt,Bool.and_eq_true,decide_eq_true_eq] at ok
  have small : within (Sparse.reference p i) 12 := weaken (replayBound p.batch ok.2 i) ok.1
  obtain ⟨v,hv⟩ := replayA i.isLt p.start p.pairs
  rw [p.beginAt] at hv
  have align : run (Sparse.reference p i) (turns (back v ++ a)) =
      run (keyState p.ring (p.key i)) (turns a) := by
    change run (lane (p.pairs.foldl (advanceA p.count) p.start) i.val) _ = _
    rw [← hv,turns,turns,List.map_append,run_append,run_back]
    rfl
  have tail := (HA.sparseAnchor _ small (back v ++ a)).resolve_right
    (fun h => bad (align ▸ h))
  obtain ⟨u,hu,hc,he⟩ := tail
  exact ⟨u,hu,align ▸ Multi.realizes _ u (back v ++ a) hc he⟩

end Triple

theorem colourBalance {x : Entry}
    (h : ∀ a : Block, within (run (keyState x.1 x.2) (turns a)) 22) :
    balanced x.2 := by
  have reach {s : State} (w : List Move) (fr : framed (run s w)) : framed s := by
    induction w generalizing s with
    | nil => exact fr
    | cons m w ih =>
      have h := framed_run (ih (s := step s m) fr) [inverse m]
      change framed (step (step s m) (inverse m)) at h
      rwa [undo_step] at h
  obtain ⟨w,_,r,hr⟩ := h []
  have bal := balancedB (reach (s := keyState x.1 x.2) w ⟨r,[],hr.symm⟩)
  have recover : bColours (keyState x.1 x.2) = x.2 := by
    funext j
    have read : ∀ j : Tip, let q := tipSite 2 j
        ¬q.val < 24 ∧ Projection.centre true q ∧
        Fin.ofNat 12 (if q.val < 51 then q.val - 45 else q.val - 48) = j := by decide +kernel
    simp only [bColours,Function.comp_apply,keyState,(read j).1,(read j).2.1,
      (read j).2.2,↓reduceIte]
  rwa [recover] at bal

end Fto.Physical.KeyBatch
