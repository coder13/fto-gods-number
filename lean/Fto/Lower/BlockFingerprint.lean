import Fto.Lower.BlockLedger
namespace Fto.Lower.BlockRelabel
open LegalCoordinates BlockLadder GlobalCheckerBBridge
open GlobalCheckerOrbit (block)
open Algebra (Shift)

def triple (s : State) (a b c : Site) :=
  (2^(s a - 24) + 2^(s b - 24) + 2^(s c - 24) : Nat)^3

def signature (s : State) := triple s 29 31 35 + triple s 24 27 33 +
  triple s 28 30 32 + triple s 25 26 34

def permute (s : State) (j : Fin 20) :=
  if h : j.val < 8 then step s (bMove ⟨j.val,h⟩)
  else GlobalCheckerOrbit.rotate (Fin.ofNat 12 (j.val-8)) s

set_option maxHeartbeats 1200000 in
theorem stable (s : State) (j : Fin 20) : signature (permute s j) = signature s := by
  have vals : ∀ i : Fin 20, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 ∨ i = 4 ∨ i = 5 ∨ i = 6 ∨ i = 7 ∨
    i = 8 ∨ i = 9 ∨ i = 10 ∨ i = 11 ∨ i = 12 ∨ i = 13 ∨ i = 14 ∨ i = 15 ∨ i = 16 ∨
    i = 17 ∨ i = 18 ∨ i = 19 := by decide +kernel
  rcases vals j with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · change triple s 31 35 29 + triple s 24 27 33 + triple s 28 30 32 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 27 33 24 + triple s 28 30 32 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 24 27 33 + triple s 30 32 28 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 24 27 33 + triple s 28 30 32 + triple s 26 34 25 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 35 29 31 + triple s 24 27 33 + triple s 28 30 32 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 33 24 27 + triple s 28 30 32 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 24 27 33 + triple s 32 28 30 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 24 27 33 + triple s 28 30 32 + triple s 34 25 26 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 29 31 35 + triple s 24 27 33 + triple s 28 30 32 + triple s 25 26 34 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 25 26 34 + triple s 28 30 32 + triple s 24 27 33 + triple s 29 31 35 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 28 30 32 + triple s 25 26 34 + triple s 29 31 35 + triple s 24 27 33 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 24 27 33 + triple s 29 31 35 + triple s 25 26 34 + triple s 28 30 32 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 35 29 31 + triple s 32 28 30 + triple s 34 25 26 + triple s 33 24 27 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 33 24 27 + triple s 34 25 26 + triple s 32 28 30 + triple s 35 29 31 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 34 25 26 + triple s 33 24 27 + triple s 35 29 31 + triple s 32 28 30 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 32 28 30 + triple s 35 29 31 + triple s 33 24 27 + triple s 34 25 26 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 31 35 29 + triple s 26 34 25 + triple s 27 33 24 + triple s 30 32 28 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 30 32 28 + triple s 27 33 24 + triple s 26 34 25 + triple s 31 35 29 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 27 33 24 + triple s 30 32 28 + triple s 31 35 29 + triple s 26 34 25 = signature s
    unfold signature triple
    ac_rfl
  · change triple s 26 34 25 + triple s 31 35 29 + triple s 30 32 28 + triple s 27 33 24 = signature s
    unfold signature triple
    ac_rfl

#print axioms stable
end Fto.Lower.BlockRelabel

namespace Fto.Lower.BlockRelabel
open LegalCoordinates BlockLadder GlobalCheckerBBridge
open GlobalCheckerOrbit (block)
open Algebra (Shift)

theorem preserved {s t : State} (h : block s t) : signature t = signature s := by
  obtain ⟨w,r,rfl⟩ := h
  have frame (u : State) : signature (GlobalCheckerOrbit.rotate r u) = signature u := by
    have a := stable u ⟨r.val+8,by omega⟩
    have e : Fin.ofNat 12 (r.val+8-8) = r := by
      apply Fin.ext
      simp [Fin.ofNat,Nat.mod_eq_of_lt r.isLt]
    simp only [permute,show ¬r.val+8 < 8 by omega,dif_neg,e] at a
    exact a
  rw [frame]
  induction w generalizing s with
  | nil => rfl
  | cons m w ih =>
    change signature (run (step s (bMove m)) (w.map bMove)) = _
    rw [ih]
    have a := stable s ⟨m.val,by omega⟩
    simpa only [permute,m.isLt,dif_pos] using a

def fingerprints (xs : List Position) := xs.map (fun s => signature s.val)

theorem apartOfDistinct {xs : List Position} (h : (fingerprints xs).Nodup) :
    xs.Pairwise apart := by
  exact (List.pairwise_map.mp h).imp (fun ne b => ne (preserved b).symm)

theorem fingerprintMass {xs : List Position} (h : (fingerprints (images xs)).Nodup)
    {k} (ok : ∀ s ∈ xs, RegionMass.Sound (region s) k) :
    RegionMass.HasMass (unionOf (images xs)) ((images xs).length * 933120) ∧
    RegionMass.Sound (unionOf (images xs)) k :=
  ⟨account (apartOfDistinct h),(certificate ok).2⟩

#print axioms fingerprintMass
end Fto.Lower.BlockRelabel
