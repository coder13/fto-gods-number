import Fto.TripleList
import Fto.TwinFinishes
import Fto.MarkedCount

namespace Fto.Physical.KeyBatch.Sparse
open Sliced Algebra Coverage

set_option maxHeartbeats 20000000
set_option maxRecDepth 4096

theorem prior {t : Triple} (h : t ∈ triples) : t.first ∈ twins := by
  rw [← paired]
  exact List.mem_map.mpr ⟨t,h,rfl⟩

theorem covered {t : Triple} (h : t ∈ triples) (i : Fin t.main.count)
    (m : byte t.marked i.val ≠ 0) (a : Block) :
    within (run (keyState t.main.ring (t.main.key i)) (turns a)) 22 :=
  Triple.allShifts (List.all_eq_true.mp certified t h)
    (List.all_eq_true.mp valid t.first (prior h))
    (List.all_eq_true.mp checked t.main (mainListed (prior h))) i m a

def flags := triples.map Triple.combined

theorem totalMarked :
    (flags.map fun t =>
      ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).length).sum =
      509821 := by
  simp only [markedBytesEq]
  decide +kernel

theorem outstanding :
    ((flags.map fun t => t.main.count).sum -
     (flags.map fun t =>
        ((List.finRange t.main.count).filter fun i => byte t.marked i.val != 0).length).sum)
       * Shell.tails.length = 2124320 := by
  rw [totalMarked,Shell.tail_size]
  decide +kernel

def LastLanes := ∀ t ∈ triples, ∀ i : Fin t.main.count, byte t.marked i.val = 0 →
  ∀ a : Block, within (run (keyState t.main.ring (t.main.key i)) (turns a)) 22

def LastTails := ∀ t ∈ triples, ∀ i : Fin t.main.count, byte t.marked i.val = 0 →
  ∀ u ∈ Shell.tails, ∀ s, Multi.AtShift (reference t.main i) u s → within s 22

theorem fromTails (r : LastTails) : LastLanes := by
  intro t ht i m a
  apply Classical.byContradiction
  intro bad
  obtain ⟨u,hu,he⟩ := exceptions (mainListed (prior ht)) i a bad
  exact bad (r t ht i m u hu _ he)

theorem listedShifts (r : LastLanes) {k : RingId} {b : Colours}
    (h : listed k b) (a : Block) : within (run (keyState k b) (turns a)) 22 := by
  obtain ⟨p,hp,i,rfl,rfl⟩ := h
  rw [← linked,← paired] at hp
  obtain ⟨v,hv,rfl⟩ := List.mem_map.mp hp
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hv
  by_cases m : byte t.marked i.val = 0
  · exact r t ht i m a
  exact covered ht i m a

theorem finishLanes (r : LastLanes) (o : Outside) : Remaining := by
  intro k hk b hb hn a
  by_cases h : listed k b
  · exact listedShifts r h a
  exact o k hk b hb hn h a

theorem triple32 (entrances : Family.Missing .eleven) (r : LastTails) (o : Outside)
    (long : Family.Long .eleven) : upper 32 :=
  native32 entrances (finishLanes (fromTails r) o) long

end Fto.Physical.KeyBatch.Sparse
