import Std
namespace PiFullBCount

-- Native census inputs. Their physical interpretation is an external premise.
def hist : List Nat := [1, 8, 48, 288, 1728, 9896, 51808, 220111, 480467, 166276, 2457, 32]
def words : List Nat := [1, 16, 208, 2688, 34752, 449280, 5808384, 75091968, 970804224, 12550754304, 162258702336, 2097713479680, 27119666184192, 350608555966464, 4532738665807872, 58600166661292032, 757594863925198848, 9794340367037890560, 126623222771557072896]
def upper : Nat := 576 * ((List.range 12).map fun d => hist[d]! * (words.take (19-d)).sum).sum
def population : Nat := 11520 * (479001600 / 2) * 369600^2
-- Cumulative irreducible-word counts from the verified native rule corpus.
def filtered : List Nat := [1,17,225,2913,37665,486001,6258409,80594065,1037939365,13367396478,172155740935,2217152999118,28554185594998,367742567648516,4736069163542160,60994709647187082,785536375012169445,10116736352385407508,130291044030488209628]
def charged (budget : Nat) : Nat :=
  576 * ((List.range 12).map fun d =>
    if 5+d ≤ budget then hist[d]! * filtered[budget-5-d]! else 0).sum
theorem charged21 : charged 21 = 973665376016554678464 := by decide +kernel
theorem charged22 : charged 22 = 12539605088202167132928 := by decide +kernel
theorem charged23 : charged 23 = 161494594897583917684224 := by decide +kernel
theorem filtered_deficit : population - charged 23 = 215403005652754642315776 := by
  rw [charged23]
  decide +kernel

theorem upper_value : upper = 169474673475792096804864 := by decide +kernel
theorem population_value : population = 376897600550338560000000 := by decide +kernel
theorem deficit : population - upper = 207422927074546463195136 := by
  rw [population_value, upper_value]

-- Coverage by the enumerated keys is an explicit hypothesis.
theorem covered_le {α β : Type} (states : List α) (keys : List β)
    (decode : β → α) (hn : states.Nodup)
    (hc : ∀ x ∈ states, ∃ k ∈ keys, decode k = x) :
    states.length ≤ keys.length := by
  have hs : states ⊆ keys.map decode := by
    intro x hx
    obtain ⟨k, hk, he⟩ := hc x hx
    exact List.mem_map.mpr ⟨k, hk, he⟩
  simpa using hn.length_le_of_subset hs

theorem charged_bound {α β : Type} (states : List α) (keys : List β)
    (decode : β → α) (hn : states.Nodup)
    (hc : ∀ x ∈ states, ∃ k ∈ keys, decode k = x)
    (hk : keys.length ≤ upper) : states.length ≤ upper :=
  Nat.le_trans (covered_le states keys decode hn hc) hk

#print axioms charged_bound
#print axioms deficit
end PiFullBCount
