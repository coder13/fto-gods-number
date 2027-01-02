import EndpointFingerprint
namespace Fto.Construct23.EndpointLink0
open Fto Fto.Construct23.EndpointFingerprint Fto.Construct23.SingleBodyProbe
open Fto.Construct23.ExtendedCorner
set_option maxRecDepth 100000
set_option maxHeartbeats 0

theorem check : ∀ (r : Symmetry.Rotation) (c : Symmetry.Relabeling),
    let k : Key := (0,(r,c))
    fingerprint (Symmetry.act (r,c) (observed 0)) = (entry (rank k)).1 ∧
    (entry (rank k)).2 = number k := by
  decide +kernel

#print axioms check
end Fto.Construct23.EndpointLink0
