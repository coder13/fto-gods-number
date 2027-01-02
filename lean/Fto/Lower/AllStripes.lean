import Fto.Lower.TrimRectangle
namespace Fto.Lower.AllStripes
open LegalCoordinates BlockLadder BlockRelabel RegionMass
open Algebra (Shift eWord cWord move)
open PinnedSymmetry (change)

def root (w : List Move) : Position := ⟨run solved w, w, rfl⟩
def entry (w : List Move) (v : List Shift) : Position :=
  ⟨_,legal_run (root w).property (v.map move)⟩

theorem complete (w : List Move) (v : List Shift) (d : Nat)
    (budget : w.length + d ≤ 12) (hd : d < 12)
    (i : Shell.Index) (hc : cWord v = Shell.perm i)
    (hit : (Shell.reach i).testBit (Shell.addr d (eWord v)) = true) :
    Sound (region (entry w v)) 23 := by
  have base : within (root w).val w.length := by
    refine ⟨Fto.Lower.undo w,by rw [undo_length];exact Nat.le_refl _,?_⟩
    change goal (run (run solved w) _)
    rw [run_undo]
    exact ⟨0,funext (by decide +kernel)⟩
  have bound := Shell.witness HA.valid d hd i (eWord v) hit
  rw [← hc] at bound
  exact short (s:=entry w v) (n:=12) (weaken (Shell.via _ base v bound) budget)

theorem disjointUnion (xs : List Position) (sep : xs.Pairwise apart)
    (ok : ∀ t ∈ xs, ∃ w v d i c, c ∈ indices ∧ t = change (entry w v) c ∧
      w.length + d ≤ 12 ∧ d < 12 ∧ cWord v = Shell.perm i ∧
      (Shell.reach i).testBit (Shell.addr d (eWord v)) = true) :
    HasMass (unionOf xs) (xs.length*933120) ∧ Sound (unionOf xs) 23 := by
  refine ⟨account sep,?_⟩
  rintro x ⟨t,ht,hx⟩
  obtain ⟨w,v,d,i,c,hc,rfl,hb,hd,he,hh⟩ := ok t ht
  exact BlockRelabel.shift (complete w v d hb hd i he hh) c hc x hx
#print axioms disjointUnion
end Fto.Lower.AllStripes
