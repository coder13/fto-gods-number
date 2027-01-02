import Fto.FamilyCertificate

-- Generated from neighbour ledger 6fb29eb8a85e9b9c906e52fd7f6fc1598a37b4dc3333bd656e24f1a40841b5b3, SHA-256 3336a53f2303baf91f2b7d665ea8c71e3db8a294b843c70843a59f13860da5f3.
namespace Fto.Examples.Neighbor6fb29eb8a85e9b9c
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2727272828282529292a2a2a2b2b2b2424242629262525261c212223201f1e1d1b1a1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor6fb29eb8a85e9b9c
