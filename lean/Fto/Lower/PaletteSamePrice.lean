import Fto.Lower.GlobalCheckerCells
namespace Fto.Lower.PaletteSamePrice
open GlobalCheckerCells GlobalFrontierOverlap

def rows : List Line := [
  ⟨14439938,119599880500,60889699,26713704065⟩,
  ⟨184478127,1381542299012,33843394,21025084828⟩]

/-- Conditional arithmetic for the native free-alignment AA key census. -/
theorem pricedAA {X : Type} (book : Line → Occurrences X) (population : Nat)
    (counts : ∀ r ∈ rows, matchesLine r (book r))
    (distinct : total rows (fun r => paid (book r)) ≤ population) :
    49774068577675391102 ≤ population := by
  have cert : total rows bound = 49774068577675391102 := by decide +kernel
  rw [← cert]
  exact priced rows book population counts distinct

#print axioms pricedAA
end Fto.Lower.PaletteSamePrice
