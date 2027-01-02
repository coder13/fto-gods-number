import Fto.FamilyCertificate

-- Generated from neighbour ledger 6c3d7c538f0e759bac772461a1381eb3cd298233b8fcfdd7e5feeebb448047b8, SHA-256 51e6958f9e7f1735abbe2acd20999738d4eb0251d6299172cdf752b2f7608c79.
namespace Fto.Examples.Neighbor6c3d7c538f0e759b
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2b2a28272a2b2629252b28272a27282524292626242924252021221c1b231d1a1f1e1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor6c3d7c538f0e759b
