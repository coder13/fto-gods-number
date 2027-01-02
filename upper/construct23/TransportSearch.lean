import Std

/-! A finite certificate interface for the centralizer join. The caller
    supplies the physical group operations and a complete element list. -/
namespace Fto.Construct23.TransportSearch

class Laws (G : Type) extends Mul G, Inv G, One G where
  assoc : ∀ a b c : G, (a * b) * c = a * (b * c)
  one_mul : ∀ a : G, 1 * a = a
  mul_one : ∀ a : G, a * 1 = a
  inv_mul : ∀ a : G, a⁻¹ * a = 1
  mul_inv : ∀ a : G, a * a⁻¹ = 1

variable {G : Type} [Laws G]

theorem left_cancel {a b c : G} (h : a * b = a * c) : b = c := by
  have e := congrArg (fun x => a⁻¹ * x) h
  simpa only [← Laws.assoc, Laws.inv_mul, Laws.one_mul] using e

def candidates [DecidableEq G] (all : List G) (h r : G) : List G :=
  (all.filter (fun z => decide (r * z = z * r))).map (fun z => h * z)

/-- The centralizer search is complete and sound if `all` enumerates the
    group and `h` is a checked reference transporter. -/
theorem candidates_iff [DecidableEq G] (all : List G) (complete : ∀ z : G, z ∈ all)
    (d r h : G) (transport : d * h = h * r) (g : G) :
    g ∈ candidates all h r ↔ d * g = g * r := by
  constructor
  · intro hg
    obtain ⟨z, hz, he⟩ := List.mem_map.mp hg
    have hc : r * z = z * r := of_decide_eq_true (List.mem_filter.mp hz).2
    subst g
    calc
      d * (h * z) = (d * h) * z := (Laws.assoc _ _ _).symm
      _ = (h * r) * z := by rw [transport]
      _ = h * (r * z) := Laws.assoc _ _ _
      _ = h * (z * r) := by rw [hc]
      _ = (h * z) * r := (Laws.assoc _ _ _).symm
  · intro hg
    let z := h⁻¹ * g
    have hz : h * z = g := by
      dsimp [z]
      rw [← Laws.assoc, Laws.mul_inv, Laws.one_mul]
    have hc : r * z = z * r := by
      apply left_cancel (a := h)
      calc
        h * (r * z) = (h * r) * z := (Laws.assoc _ _ _).symm
        _ = (d * h) * z := by rw [transport]
        _ = d * (h * z) := Laws.assoc _ _ _
        _ = g * r := by rw [hz, hg]
        _ = (h * z) * r := by rw [hz]
        _ = h * (z * r) := Laws.assoc _ _ _
    exact List.mem_map.mpr ⟨z, List.mem_filter.mpr ⟨complete z, decide_eq_true hc⟩, hz⟩

/-- The implementation may store only the centralizer, provided its
    membership specification has been checked. -/
theorem centralizer_list_iff (zs : List G) (r : G)
    (central : ∀ z, z ∈ zs ↔ r * z = z * r)
    (d h : G) (transport : d * h = h * r) (g : G) :
    g ∈ zs.map (fun z => h * z) ↔ d * g = g * r := by
  constructor
  · intro hg
    obtain ⟨z, hz, he⟩ := List.mem_map.mp hg
    have hc := (central z).mp hz
    subst g
    calc
      d * (h * z) = (d * h) * z := (Laws.assoc _ _ _).symm
      _ = (h * r) * z := by rw [transport]
      _ = h * (r * z) := Laws.assoc _ _ _
      _ = h * (z * r) := by rw [hc]
      _ = (h * z) * r := (Laws.assoc _ _ _).symm
  · intro hg
    let z := h⁻¹ * g
    have hz : h * z = g := by
      dsimp [z]
      rw [← Laws.assoc, Laws.mul_inv, Laws.one_mul]
    have hc : r * z = z * r := by
      apply left_cancel (a := h)
      calc
        h * (r * z) = (h * r) * z := (Laws.assoc _ _ _).symm
        _ = (d * h) * z := by rw [transport]
        _ = d * (h * z) := Laws.assoc _ _ _
        _ = g * r := by rw [hz, hg]
        _ = (h * z) * r := by rw [hz]
        _ = h * (z * r) := Laws.assoc _ _ _
    exact List.mem_map.mpr ⟨z, (central z).mpr hc, hz⟩

/-- Equality at the corners forces the other local coordinate. This
    permits scanning one affordable list and checking the forced partner. -/
theorem forced_partner (a b p q d : G) :
    a * p = (b * d) * q ↔ d = b⁻¹ * ((a * p) * q⁻¹) := by
  constructor
  · intro h
    calc
      d = b⁻¹ * (b * d) := by rw [← Laws.assoc, Laws.inv_mul, Laws.one_mul]
      _ = b⁻¹ * ((a * p) * q⁻¹) := by
        rw [h, Laws.assoc (b * d), Laws.mul_inv, Laws.mul_one]
  · intro h
    rw [h, ← Laws.assoc b, Laws.mul_inv, Laws.one_mul,
      Laws.assoc (a * p), Laws.inv_mul, Laws.mul_one]

#print axioms candidates_iff
#print axioms centralizer_list_iff
#print axioms forced_partner
end Fto.Construct23.TransportSearch
