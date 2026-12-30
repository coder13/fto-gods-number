import Fto.PairSubset

namespace Fto.Physical.KeyBatch.ReturnUnion
open Algebra Coverage Sliced

def earlier := Union.keys ++ ReturnShort.entries
def covered (ts : List Triple) := earlier ++ ts.flatMap Triple.selected

theorem sizeOfCovered (ts : List Triple) :
    (covered ts).length = 1263509 + (ts.map (fun t => Sparse.markedBytes t.combined)).sum := by
  rw [covered,earlier,List.length_append,List.length_append,Union.size,ReturnShort.length,
    List.length_flatMap]
  simp only [Triple.selectedSize]

theorem distinctCovered {ts : List Triple}
    (h : (earlier ++ (ts.map Triple.main).flatMap Page.entries).Nodup) :
    (covered ts).Nodup := by
  refine List.Nodup.sublist ?_ h
  exact List.Sublist.append (List.Sublist.refl _) (Triple.selectedSub ts)

theorem allShifts {ts : List Triple}
    (ok : ts.all Triple.direct = true)
    (primary : (ts.map Triple.main).all (fun p => p.goodAt 12) = true)
    {x : Entry} (h : x ∈ covered ts) (a : Block) :
    within (run (keyState x.1 x.2) (turns a)) 22 := by
  rcases List.mem_append.mp h with h | h
  · rcases List.mem_append.mp h with h | h
    · exact Union.allShifts h a
    · exact ReturnShort.everyShift h a
  exact Triple.allSelected ok primary h a

theorem labels {ts : List Triple}
    (good : (ts.map Triple.main).all (fun p => Family.required .eleven p.ring) = true)
    {x : Entry} (h : x ∈ covered ts) : Family.required .eleven x.1 = true := by
  rcases List.mem_append.mp h with h | h
  · rcases List.mem_append.mp h with h | h
    · exact Union.labels h
    · exact ReturnShort.required h
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp ((Triple.selectedSub ts).subset h)
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  exact List.all_eq_true.mp good p hp

def Unmarked (ts : List Triple) := ∀ t ∈ ts, ∀ i : Fin t.main.count, byte t.marked i.val = 0 →
  ∀ u ∈ Shell.tails, ∀ s, Multi.AtShift (Sparse.reference t.main i) u s → within s 22

def Outside (ts : List Triple) := ∀ k, Family.required .eleven k = true →
  ∀ b, balanced b → (k,b) ∉ earlier → (k,b) ∉ (ts.map Triple.main).flatMap Page.entries →
  ∀ a : Block, within (run (keyState k b) (turns a)) 22

theorem finish {ts : List Triple} (ok : ts.all Triple.direct = true)
    (primary : (ts.map Triple.main).all (fun p => p.goodAt 12) = true)
    (tail : Unmarked ts) (outside : Outside ts) : Family.Short .eleven := by
  intro k hk b hb a
  by_cases h : (k,b) ∈ earlier
  · exact allShifts ok primary (x := (k,b)) (List.mem_append.mpr (Or.inl h)) a
  by_cases h' : (k,b) ∈ (ts.map Triple.main).flatMap Page.entries
  · obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h'
    obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp
    have hp := List.all_eq_true.mp primary t.main (List.mem_map_of_mem ht)
    obtain ⟨i,_,eq⟩ := List.mem_map.mp he
    have e : (t.main.ring,t.main.key i) = (k,b) := eq
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj e
    by_cases hm : byte t.marked i.val = 0
    · apply Classical.byContradiction
      intro bad
      obtain ⟨u,hu,he⟩ := Triple.anyTail hp i a bad
      exact bad (tail t ht i hm u hu _ he)
    exact Triple.directShift (List.all_eq_true.mp ok t ht) hp i hm a
  exact outside k hk b hb h h' a

end Fto.Physical.KeyBatch.ReturnUnion
