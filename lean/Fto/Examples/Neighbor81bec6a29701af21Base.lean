import Fto.FamilyCertificate

-- Generated from neighbour ledger 81bec6a29701af212a9386386e464a1e0c9f4458acba93c060e6d2bdd9e15f63, SHA-256 623a9e77516de960294d9ec1e870028f857a7888f961400ce06e97a303fb0dae.
namespace Fto.Examples.Neighbor81bec6a29701af21
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2827282b2b282929292a2a2a2b2727262626252525242424231d21201f221e1c1b1a1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor81bec6a29701af21
