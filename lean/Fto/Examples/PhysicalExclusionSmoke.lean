import Fto.Lower.PhysicalCertificate
import Fto.Examples.GeneratedExclusionSmoke

/-! The depth-two exclusion example also excludes a sticker solution. -/
namespace Fto.Examples.PhysicalExclusionSmoke

theorem excluded : ∃ w : List Move,
    ¬ Fto.StickerBridge.solvable (Fto.StickerBridge.play Fto.StickerBridge.start w) 2 :=
  Fto.Lower.PhysicalCertificate.exclusion
    GeneratedExclusionSmoke.legal_candidate GeneratedExclusionSmoke.excluded

#print axioms excluded
end Fto.Examples.PhysicalExclusionSmoke
