import GatewayPhysical

/-! Physical controls for the one- and two-turn gateway arrivals.
    Native A.tsv is a 60-site state; no quotient coordinates are used to
    establish these solutions. -/
namespace Fto.Construct23.GatewayControls
open Fto
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def sample : State := fun i => (#[2, 6, 0, 4, 5, 7, 1, 3, 6, 5, 3, 0, 7, 2, 4, 1, 1, 4, 0, 3, 2, 7, 5, 6, 28, 29, 30, 31, 24, 25, 26, 27, 32, 33, 34, 35, 36, 37, 41, 37, 36, 38, 38, 41, 37, 39, 40, 42, 40, 39, 43, 41, 38, 36, 42, 43, 39, 43, 42, 40])[i.val]!

def solution : List Move := [2, 5, 14, 3, 0, 10, 14, 5, 11, 15, 2, 4, 15, 14, 5, 14, 1, 5, 2, 12, 2, 15, 13]

theorem physical : run sample solution = solved := by
  funext i
  have h : ∀ j : Site, run sample solution j = solved j := by decide +kernel
  exact h i

theorem control_one : within (run sample [2]) 22 := by
  refine ⟨[5, 14, 3, 0, 10, 14, 5, 11, 15, 2, 4, 15, 14, 5, 14, 1, 5, 2, 12, 2, 15, 13], by decide, ?_⟩
  refine ⟨0, ?_⟩
  funext i
  have h : ∀ j : Site, run (run sample [2]) [5, 14, 3, 0, 10, 14, 5, 11, 15, 2, 4, 15, 14, 5, 14, 1, 5, 2, 12, 2, 15, 13] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i

theorem control_two : within (run sample [2, 5]) 21 := by
  refine ⟨[14, 3, 0, 10, 14, 5, 11, 15, 2, 4, 15, 14, 5, 14, 1, 5, 2, 12, 2, 15, 13], by decide, ?_⟩
  refine ⟨0, ?_⟩
  funext i
  have h : ∀ j : Site, run (run sample [2, 5]) [14, 3, 0, 10, 14, 5, 11, 15, 2, 4, 15, 14, 5, 14, 1, 5, 2, 12, 2, 15, 13] j =
      solved (Fin.ofNat 60 (readSite (frameRow 0) j)) := by decide +kernel
  exact h i

/-- Representative of native selected pattern 04b.136.289.57a. -/
def representative_one : State := fun i => (#[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 37, 36, 39, 37, 39, 38, 45, 46, 47, 48, 49, 50, 38, 39, 36, 54, 55, 56, 57, 58, 59])[i.val]!

theorem aligned_one : GatewayKey.key (run sample [2]) =
    GatewayKey.key representative_one := by
  funext i j
  have h : ∀ a b : Site, GatewayKey.key (run sample [2]) a b =
      GatewayKey.key representative_one a b := by decide +kernel
  exact h i j

/-- Representative of native selected pattern 049.136.28a.57b. -/
def representative_two : State := fun i => (#[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 37, 36, 39, 37, 39, 38, 45, 46, 47, 48, 49, 50, 36, 38, 39, 54, 55, 56, 57, 58, 59])[i.val]!

theorem aligned_two : GatewayKey.key (run sample [2, 5]) =
    GatewayKey.key representative_two := by
  funext i j
  have h : ∀ a b : Site, GatewayKey.key (run sample [2, 5]) a b =
      GatewayKey.key representative_two a b := by decide +kernel
  exact h i j

#print axioms control_one
#print axioms control_two
end Fto.Construct23.GatewayControls
