import Std

/-! Projection of a group orbit to a canonical base.
The action and its concrete native realization are separate inputs. -/
namespace Fto.Lower.TargetFiber

variable {G X B : Type}
variable (act : G → X → X) (mul : G → G → G) (inv : G → G)
variable (compose : ∀ g h x, act (mul g h) x = act g (act h x))
variable (cancel : ∀ g x, act (inv g) (act g x) = x)
variable (base : X → B) (onBase : G → B → B)
variable (equiv : ∀ g x, base (act g x) = onBase g (base x))

include mul inv compose cancel equiv in
/-- Once one image has the chosen base, all images in that fibre are
obtained by its base stabilizer. This permits independent corner indexing
after edge and centre normalization. -/
theorem fibre (g : G) (x z : X) (hbase : base z = base (act g x)) :
    (∃ h, act h x = z) ↔
      ∃ k, onBase k (base (act g x)) = base (act g x) ∧ act k (act g x) = z := by
  constructor
  · rintro ⟨h, hh⟩
    have hz : act (mul h (inv g)) (act g x) = z := by
      rw [compose, cancel, hh]
    refine ⟨mul h (inv g), ?_, hz⟩
    rw [← equiv, hz, hbase]
  · rintro ⟨k, _, hk⟩
    exact ⟨mul k g, (compose k g x).trans hk⟩

end Fto.Lower.TargetFiber
