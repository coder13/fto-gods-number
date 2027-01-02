import Std

namespace Fto.Lower.EdgeDetour

/-- Earliest edge checkpoint in any successful route, allowing a sentinel
larger than 23 for classes without a solution in budget. -/
theorem late (edge first s delay : Nat) (near : edge + delay ≤ s+1)
    (excluded : s < first) : edge + delay ≤ first := by omega

def near9 : Nat := (239500800-246924-288) * (11520*369600^2/576)
def census : Nat := 654336112126691174304

theorem six (lateClasses earlyClasses : Nat)
    (partition : near9 ≤ lateClasses + earlyClasses)
    (cap : earlyClasses ≤ 317097186656749371222) :
    336563521657772228778 ≤ lateClasses ∧ census < 2*lateClasses := by
  unfold near9 at partition
  unfold census
  omega

theorem eight (lateClasses earlyClasses : Nat)
    (partition : near9 ≤ lateClasses + earlyClasses)
    (cap : earlyClasses ≤ 513525115575053984982) :
    140135592739467615018 ≤ lateClasses := by
  unfold near9 at partition
  omega

#print axioms late
#print axioms six
#print axioms eight
end Fto.Lower.EdgeDetour
