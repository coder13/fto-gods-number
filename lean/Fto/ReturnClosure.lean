import Fto.ReturnCensus

namespace Fto.Physical.KeyBatch.ReturnUnion
open Algebra Sliced Coverage ReturnTwelve

set_option maxHeartbeats 1000000
set_option maxRecDepth 8192

/-- The fourth list uses two kinds of proof. Marked entries have a
compatible alternate anchor. The remaining entries use one replay
for each possible tail of the primary anchor. -/
private theorem fourth {bundles : List TailBundle} {ts : List Triple}
    (connected : bundles.map TailBundle.stage = ts)
    (ready : ∀ b ∈ bundles, b.Ready) (valid : ts.all Triple.direct = true)
    (hp : (ts.map Triple.main).all (fun p => p.goodAt 12) = true)
    {x : Entry} (h : x ∈ (ts.map Triple.main).flatMap Page.entries) : solves x := by
  obtain ⟨p,hp',he⟩ := List.mem_flatMap.mp h
  obtain ⟨t,ht,rfl⟩ := List.mem_map.mp hp'
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  intro a
  by_cases hm : byte t.marked i.val = 0
  · rw [← connected] at ht
    obtain ⟨b,hb,rfl⟩ := List.mem_map.mp ht
    exact TailBundle.covers (ready b hb) i hm a
  exact Triple.directShift (List.all_eq_true.mp valid t ht)
    (List.all_eq_true.mp hp t.main (List.mem_map_of_mem ht)) i hm a

theorem fromBundles {bundles : List TailBundle}
    (connected : bundles.map TailBundle.stage = pairs)
    (ready : ∀ b ∈ bundles, b.Ready) {x : Entry} (hx : x ∈ reached) : solves x := by
  rcases List.mem_append.mp hx with h | h
  · exact firstShifts h
  exact fourth connected ready ReturnTwelve.valid primary (x := x)
    (by rw [ReturnTwelve.linked]; exact h)

theorem reachedLabels {x : Entry} (hx : x ∈ reached) :
    Family.required .eleven x.1 = true := by
  rcases List.mem_append.mp hx with h | h
  · rcases List.mem_append.mp h with h | h
    · exact Union.labels h
    exact ReturnShort.required h
  obtain ⟨p,hp,he⟩ := List.mem_flatMap.mp h
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp he
  have good : ReturnTwelve.pages.all
      (fun p => Family.required .eleven p.ring) = true := by decide +kernel
  exact List.all_eq_true.mp good p hp

def Remaining : Prop := ∀ x : Entry, shortKey x → x ∉ reached → solves x

theorem closeShort (listed : ∀ x ∈ reached, solves x) (rest : Remaining) :
    Family.Short .eleven := by
  intro k hk b hb
  change solves (k,b)
  rcases Classical.em ((k,b) ∈ reached) with h | h
  · exact listed (k,b) h
  exact rest (k,b) ⟨hk,hb⟩ h

end Fto.Physical.KeyBatch.ReturnUnion
