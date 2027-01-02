import Fto.FamilyCertificate

-- Generated from neighbour ledger e0c2bd91d7f1238bfa6c154893a5882787f60ebdc13ecdcaec337668bfd2f617, SHA-256 8c1edfe6b35078cf1d87e7b6d87a0da147c46a8567e6e7864adc428bdc7c3b0f.
namespace Fto.Examples.Neighbore0c2bd91d7f1238b
open Fto.Sliced Fto.FamilyCertificate
set_option maxRecDepth 30000
set_option maxHeartbeats 500000000

def base : State := readSite 0x2727272828282424242b2b2b2a2a2a2525252929292626261e1a1f1b23211d1c22201918040103000702060505060003020701040705030106020400
theorem bound : ∀ p, base p < 60 := by decide +kernel

end Fto.Examples.Neighbore0c2bd91d7f1238b
