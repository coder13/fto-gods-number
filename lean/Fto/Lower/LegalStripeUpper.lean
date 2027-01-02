import Fto.Lower.LegalSymmetrySchedule
import Fto.Lower.TargetSchedule

/-! A conservative physical schedule using the proved legal factoradic
coordinates. Unlike the compressed native edge census, this schedule
includes all factoradic edge ranks and filters to legal canonical states.
It requires no assumption about a native compressed edge catalogue. -/
namespace Fto.Lower.LegalStripeUpper
open Fto Fto.Lower.LegalCoordinates Fto.Lower.TargetSchedule

def bodies : Nat := PermutationIndex.factorial 12 * (369600 * 369600)
def total : Nat := bodies * 11520

noncomputable def bodyRank (x : Position) : Fin bodies :=
  let k := coordinates x
  ⟨pack k.1 ⟨pack k.2.1 k.2.2.1, pack_lt _ _⟩, pack_lt _ _⟩

noncomputable def slot (x : Position) : Nat :=
  pack (bodyRank x) (coordinates x).2.2.2

theorem slot_bound (x : Position) : slot x < total :=
  pack_lt _ _

theorem slot_body (x : Position) : slot x / 11520 = (bodyRank x).val :=
  pack_div _ _

theorem slot_corner (x : Position) : slot x % 11520 = (coordinates x).2.2.2.val :=
  pack_mod _ _

theorem slot_injective : Function.Injective slot := by
  intro x y h
  obtain ⟨hb, hc⟩ := pack_injective h
  have hb' := congrArg Fin.val hb
  change pack _ _ = pack _ _ at hb'
  obtain ⟨he, hab⟩ := pack_injective hb'
  have hab' := congrArg Fin.val hab
  obtain ⟨ha, hd⟩ := pack_injective hab'
  apply coordinates_injective
  exact Prod.ext he (Prod.ext ha (Prod.ext hd hc))

def owner {n : Nat} (hn : 0 < n) (i : Nat) : Fin n :=
  ⟨i / 11520 % n, Nat.mod_lt _ hn⟩

theorem owner_body {n : Nat} (hn : 0 < n) (x : Position) :
    (owner hn (slot x)).val = (bodyRank x).val % n := by
  simp only [owner, slot_body]

/-- A certificate for every legal canonical target in its body-owned stripe
implies the physical upper bound. This is conditional on all such
certificates, including those in the exceptional edge-stabilizer cases. -/
theorem upper_of_stripes {n : Nat} (hn : 0 < n)
    (checked : ∀ (j : Fin n) (x : Position),
      LegalSymmetrySchedule.normal x = x → owner hn (slot x) = j →
      within x.val 23) : upper 23 := by
  intro s hs
  let x : Position := ⟨s,hs⟩
  let y : Position := LegalSymmetrySchedule.normal x
  have hy : LegalSymmetrySchedule.normal y = y :=
    LegalSymmetrySchedule.normal_idem x
  have hw := checked (owner hn (slot y)) y hy rfl
  exact (LegalSymmetrySchedule.within_transport
    (LegalSymmetrySchedule.related x)).mpr hw

#print axioms slot_injective
#print axioms upper_of_stripes
end Fto.Lower.LegalStripeUpper
