import Fto.Certified
import Fto.CensusPoints
import Fto.StretchPages.Extended00
import Fto.StretchPages.Extended01
import Fto.StretchPages.Extended02
import Fto.StretchPages.Extended03
import Fto.StretchPages.Extended04
import Fto.StretchPages.Extended05
import Fto.StretchPages.Extended06
import Fto.StretchPages.Remaining00
import Fto.StretchPages.Remaining01
import Fto.StretchPages.Remaining02
import Fto.StretchPages.Remaining03
import Fto.StretchPages.CensusPoints00
import Fto.StretchPages.CensusPoints01
import Fto.StretchPages.CensusPoints02
import Fto.StretchPages.CensusPoints03
import Fto.StretchPages.CensusPoints04
import Fto.StretchPages.CensusPoints05
import Fto.StretchPages.CensusPoints06
namespace Fto.Sliced.Stretch
theorem allExtended : ∀ b ∈ Extended.batches, Short b := by
  simp only [Extended.batches, List.forall_mem_cons]
  exact ⟨ExtendedB0000, ExtendedB0001, ExtendedB0002, ExtendedB0003, ExtendedB0004, ExtendedB0005, ExtendedB0006, ExtendedB0007, ExtendedB0008, ExtendedB0009, ExtendedB0010, ExtendedB0011, ExtendedB0012, ExtendedB0013, ExtendedB0014, ExtendedB0015, ExtendedB0016, ExtendedB0017, ExtendedB0018, ExtendedB0019, ExtendedB0020, ExtendedB0021, ExtendedB0022, ExtendedB0023, ExtendedB0024, by simp⟩

theorem allRemaining : ∀ b ∈ Remaining.batches, Short b := by
  simp only [Remaining.batches, List.forall_mem_cons]
  exact ⟨RemainingB0000, RemainingB0001, RemainingB0002, RemainingB0003, RemainingB0004, RemainingB0005, RemainingB0006, RemainingB0007, RemainingB0008, RemainingB0009, RemainingB0010, RemainingB0011, RemainingB0012, RemainingB0013, by simp⟩

theorem allCensusPoints : ∀ b ∈ CensusPoints.batches, Short b := by
  simp only [CensusPoints.batches, List.forall_mem_cons]
  exact ⟨CensusPointsB0000, CensusPointsB0001, CensusPointsB0002, CensusPointsB0003, CensusPointsB0004, CensusPointsB0005, CensusPointsB0006, CensusPointsB0007, CensusPointsB0008, CensusPointsB0009, CensusPointsB0010, CensusPointsB0011, CensusPointsB0012, CensusPointsB0013, CensusPointsB0014, CensusPointsB0015, CensusPointsB0016, CensusPointsB0017, CensusPointsB0018, CensusPointsB0019, CensusPointsB0020, CensusPointsB0021, CensusPointsB0022, CensusPointsB0023, CensusPointsB0024, CensusPointsB0025, CensusPointsB0026, by simp⟩

end Fto.Sliced.Stretch
