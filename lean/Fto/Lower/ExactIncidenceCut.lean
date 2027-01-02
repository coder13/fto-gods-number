import Std

/-! Numerical certificate for a checkerboard incidence cut.

Each side partitions a sector into equal-size slices. A cut retains
some A slices and some B slices. Four quadrant counts describe their
intersection and complements. The theorem only needs a cut certificate;
it does not trust the algorithm that found the cut.
-/
namespace Fto.Lower.ExactIncidenceCut

/-- The retained intersection can be reconstructed from its complements.
All counts are integer counts of physical positions. -/
theorem intersection_identity
    (total retained aOutside bOutside bothOutside : Int)
    (partition : retained + aOutside + bOutside + bothOutside = total)
    (gA gB : Int)
    (a : aOutside + bothOutside = gA)
    (b : bOutside + bothOutside = gB) :
    retained = total - gA - gB + bothOutside := by omega

/-- Upper bounds on catalogue coverage in retained slices give a lower
bound on holes. The extra allowance may cover arbitrary positions. -/
theorem holes_bound
    (total retained aOutside bOutside bothOutside gA gB : Int)
    (partition : retained + aOutside + bOutside + bothOutside = total)
    (a : aOutside + bothOutside = gA)
    (b : bOutside + bothOutside = gB)
    (capA capB extra covered holes : Int)
    (capacity : covered ≤ capA + capB + extra)
    (account : retained ≤ covered + holes) :
    total - gA - gB + bothOutside - capA - capB - extra ≤ holes := by
  have h := intersection_identity total retained aOutside bOutside bothOutside partition gA gB a b
  omega

/-- Any proposed excluded slices give a valid cut. The overlap count
of the excluded sets is essential, including for partial capacities. -/
theorem complement_bound
    (total gA gB overlap retained aOutside bOutside : Int)
    (partition : retained + aOutside + bOutside + overlap = total)
    (a : aOutside + overlap = gA)
    (b : bOutside + overlap = gB)
    (capacity covered holes : Int)
    (cap : covered ≤ capacity)
    (account : retained ≤ covered + holes) :
    total - gA - gB + overlap - capacity ≤ holes := by omega

#print axioms holes_bound
#print axioms complement_bound
end Fto.Lower.ExactIncidenceCut
