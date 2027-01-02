import Fto.FamilyCertificate

-- Generated from neighbour ledger ff17d794ce6222d51a8a12720c6b0de2182f434a99067a45c8ba892168335b4d, SHA-256 9e09e6ca04388216eeb4a1772352807a197dc11fb17a23351c2ad8947e2d63f1.
namespace Fto.Examples.Neighborff17d794ce6222d5
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x282b2a272a2b2429242b2827282a272526292625292426251b2122231d1a201c1f1e1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighborff17d794ce6222d5
