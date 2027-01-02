import Fto.FamilyCertificate

-- Generated from neighbour ledger 6be72645292cb97db7ce8d48bc596859ab928920f4b857cd78b5b7ce3436603d, SHA-256 c7231e60370cc44d61e4371ada39c71867520756b3f5b9fd6cd9c8abb1cf452b.
namespace Fto.Examples.Neighbor6be72645292cb97d
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2b2b27282a2a2629242a28282b27272525262929252624242021221c1b231d1a1f1e1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbor6be72645292cb97d
