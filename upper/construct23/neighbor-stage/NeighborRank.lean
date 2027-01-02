import FixedBodyCriterion

namespace Fto.NeighborStage
open Fto Fto.Construct23.FixedBodyCriterion

/-- A rank list is the exact index projection of a checked sparse bank. -/
def indices {body : State} (bs : List (RankBatch body 23)) : List Nat :=
  (bs.flatMap (fun b => List.ofFn b.rank)).map Fin.val

theorem hitOfIndex {body : State} {bs : List (RankBatch body 23)}
    {i : Fin 11520} (h : i.val ∈ indices bs) : rankHit bs i := by
  obtain ⟨j,hj,he⟩ := List.mem_map.mp h
  obtain ⟨b,hb,hj⟩ := List.mem_flatMap.mp hj
  obtain ⟨k,hk⟩ := List.mem_ofFn.mp hj
  have e : b.rank k = i := by
    apply Fin.ext
    rw [hk]
    exact he
  exact ⟨b,hb,k,e⟩

theorem coveredIndex {body : State} {bs : List (RankBatch body 23)}
    {i : Fin 11520} (h : i.val ∈ indices bs) :
    within (Fto.Fibre.join body (Fto.Fibre.corner i)) 23 :=
  rankCovered (hitOfIndex h)

/-- Exact remaining indices after a sound prior mask and the checked bank. -/
def holes {body : State} (mask : Nat) (bs : List (RankBatch body 23)) : List Nat :=
  (List.range 11520).filter (fun k => !mask.testBit k && !(indices bs).contains k)

theorem memHoles {body : State} (mask : Nat) (bs : List (RankBatch body 23))
    (i : Fin 11520) : i.val ∈ holes mask bs ↔
      mask.testBit i.val = false ∧ i.val ∉ indices bs := by
  simp [holes, i.isLt]

/-- The mask soundness premise must be supplied by a physical certificate. -/
theorem holesCriterion (body : State) (mask : Nat) (bs : List (RankBatch body 23))
    (prior : ∀ i, mask.testBit i.val = true → legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) 23) :
    (∀ i : Fin 11520, i.val ∈ holes mask bs → legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fto.Fibre.sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    cases h : mask.testBit i.val with
    | true => exact prior i h hi
    | false =>
      by_cases hit : i.val ∈ indices bs
      · exact coveredIndex hit
      · exact rest i ((memHoles mask bs i).2 ⟨h,hit⟩) hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold Fto.Fibre.join
    have hn : ¬ p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

/-- Sparse form of the same criterion. The prior's exact complement is
    supplied as a short list; it need not be a proven native bitmap. -/
def residual {body : State} (old : List Nat) (bs : List (RankBatch body 23)) : List Nat :=
  old.filter (fun k => !(indices bs).contains k)

theorem listCriterion (body : State) (old : List Nat) (bs : List (RankBatch body 23))
    (prior : ∀ i : Fin 11520, i.val ∉ old → legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) 23) :
    (∀ i : Fin 11520, i.val ∈ residual old bs → legal (Fto.Fibre.join body (Fto.Fibre.corner i)) →
      within (Fto.Fibre.join body (Fto.Fibre.corner i)) 23) ↔
    ∀ s, legal s → Fto.Fibre.sameBase s body → within s 23 := by
  classical
  constructor
  · intro rest
    apply (exactCriterion body 23).1
    intro i hi
    by_cases ho : i.val ∈ old
    · by_cases hb : i.val ∈ indices bs
      · exact coveredIndex hb
      · apply rest i _ hi
        simpa [residual, List.mem_filter, hb] using ho
    · exact prior i ho hi
  · intro all i _ hi
    apply all _ hi
    intro p hp
    unfold Fto.Fibre.join
    have hn : ¬ p.val < 24 := by omega
    simp only [hn, ↓reduceIte]

end Fto.NeighborStage
