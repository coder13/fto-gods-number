import EndpointFingerprint
namespace Fto.Construct23.EndpointLinkSpec
open Fto Fto.Construct23.EndpointFingerprint Fto.Construct23.SingleBodyProbe
open Fto.Construct23.ExtendedCorner
def Good (i : Fin 29) : Prop :=
  ∀ (r : Symmetry.Rotation) (c : Symmetry.Relabeling),
    let k : Key := (i,(r,c))
    fingerprint (Symmetry.act (r,c) (observed i)) = (entry (rank k)).1 ∧
    (entry (rank k)).2 = number k
end Fto.Construct23.EndpointLinkSpec
