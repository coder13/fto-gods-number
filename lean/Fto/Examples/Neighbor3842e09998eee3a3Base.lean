import Fto.FamilyCertificate

-- Generated from neighbour ledger 3842e09998eee3a3d6db021703c60c869ce93abb9fb794f409bf44dbda4136eb, SHA-256 2f4c7deb9cc9b40db8b36e11aae1a8f105193d1a6ce6fb18c06e20e3467a7637.
namespace Fto.Examples.Neighbor3842e09998eee3a3
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2a2b2b272b2829292927282a28272a262626252525242424231d21201f221e1c1b1a1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor3842e09998eee3a3
