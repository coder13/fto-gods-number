import Fto.Lower.Check
import Fto.DiameterCertificate

-- Reference proof. Evaluation of the unfiltered tree may be prohibitive.
namespace Fto.Examples.GeneratedExclusionSmoke
open Fto.Lower
set_option maxRecDepth 30000
set_option maxHeartbeats 1000000000

def candidate : State := readSite 0x28272a2b282b292929272b2a282a2726262625252524242419221c18211e1d1f23201b1a030004010402070102040006050301070600030507020605
def legalPath : List Move := [0,2,1]
def pass (_ : Nat) (_ : State) := true
def out (k : State) := !(DiameterCertificate.same k (corners candidate))

theorem legal_candidate : legal candidate :=
  DiameterCertificate.legal_by_path candidate legalPath (by decide +kernel)

theorem excluded : ¬ within candidate 2 := by
  have safe : Safe (fun n b => pass n b = true) := fun _ _ => rfl
  have checked : audit pass out 2 (body candidate) [] = true := by decide +kernel
  have missing : out (corners candidate) = false := by decide +kernel
  intro h
  have hit := tree_complete safe (audit_sound checked) ((batch_iff rfl 2).mp h)
  exact Bool.false_ne_true (missing.symm.trans hit)

theorem lower_bound : ¬ upper 2 :=
  fun h => excluded (h candidate legal_candidate)

#print axioms legal_candidate
#print axioms excluded
#print axioms lower_bound
end Fto.Examples.GeneratedExclusionSmoke
