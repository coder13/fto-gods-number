import Fto.FamilyCertificate

-- Generated from neighbour ledger 6cf22acfb9c2042bd6905f502c2ec8a955ee4797b72ccf92c1359d85472de8a9, SHA-256 745f570193995519b23e981cf43bc762abc058eb9a9c3ee8c9c92c0bf09b2224.
namespace Fto.Examples.Neighbor6cf22acfb9c2042b
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2a2b2a27272a242926282828272b2b292526242625252924231d21201f221e1c1b1a1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor6cf22acfb9c2042b
