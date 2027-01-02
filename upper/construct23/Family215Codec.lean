import Family215Native

namespace Fto.Construct23.Family215Codec
open Fto Fto.Construct23.Family215 Fto.Construct23.Family215Native
open Fto.Construct23.CheckerSideSwap

def aMoves : List Move := [0,1,2,5,8,9,10,13]
def bMoves : List Move := [3,4,6,7,11,12,14,15]

theorem a_agrees : ∀ m, m ∈ aMoves ↔ onA m := by
  unfold aMoves onA onB
  decide +kernel

theorem b_agrees : ∀ m, m ∈ bMoves ↔ onB m := by
  unfold bMoves onB
  decide +kernel

def nativeNoncommuting (b a : Move) : Prop :=
  ∃ i : Site, nativeSrc b (nativeSrc a i) ≠ nativeSrc a (nativeSrc b i)
instance (b a : Move) : Decidable (nativeNoncommuting b a) := by
  unfold nativeNoncommuting
  infer_instance

theorem noncommute_agrees (b a : Move) :
    nativeNoncommuting b a ↔ noncommuting b a := by
  simp only [nativeNoncommuting, noncommuting, source_agrees]

def middles : List (Move × Move) :=
  (bMoves.flatMap fun b => aMoves.map fun a => (b,a)).filter
    (fun ba => decide (nativeNoncommuting ba.1 ba.2))

theorem middles_spec (b a : Move) :
    (b,a) ∈ middles ↔ onB b ∧ onA a ∧ noncommuting b a := by
  simp only [middles, List.mem_filter, List.mem_flatMap, List.mem_map,
    Prod.mk.injEq, decide_eq_true_eq, noncommute_agrees]
  constructor
  · rintro ⟨⟨b',hb,a',ha,he,hf⟩,hn⟩
    subst b'
    subst a'
    exact ⟨(b_agrees _).mp hb,(a_agrees _).mp ha,hn⟩
  · rintro ⟨hb,ha,hn⟩
    exact ⟨⟨b,(b_agrees _).mpr hb,a,(a_agrees _).mpr ha,rfl,rfl⟩,hn⟩

theorem middles_length : middles.length = 48 := by decide +kernel

#print axioms middles_spec
#print axioms middles_length
end Fto.Construct23.Family215Codec
