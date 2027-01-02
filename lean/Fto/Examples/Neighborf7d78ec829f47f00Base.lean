import Fto.FamilyCertificate

-- Generated from neighbour ledger f7d78ec829f47f00543bc4ee3d0950b477af4fb577ca83e4a4d6387f1cfbeb3b, SHA-256 e10b1f4c4b8ab904b81d186354e19182e20109446107ae666acd0c0982bfbdb9.
namespace Fto.Examples.Neighborf7d78ec829f47f00
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x272b2b282a2a2526242a2828272b272426262925292529241b2122231d1a201c1f1e1918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighborf7d78ec829f47f00
