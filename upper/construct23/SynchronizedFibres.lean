import Lean

/-! A common-label lift for checkerboard fibres. The physical relation must
    certify each lift, including its actual price. -/
namespace Fto.Construct23.SynchronizedFibres

inductive Path {A X : Type} (r : A → X → X → Prop) : List A → X → X → Prop
  | nil (x) : Path r [] x x
  | cons {a w x y z} : r a x y → Path r w y z → Path r (a::w) x z

def joint {A X Y : Type} (rx : A → X → X → Prop) (ry : A → Y → Y → Prop)
    (a : A) (s t : X × Y) := rx a s.1 t.1 ∧ ry a s.2 t.2

theorem split {A X Y : Type} {rx : A → X → X → Prop} {ry : A → Y → Y → Prop}
    {w : List A} {s t : X × Y} :
    Path (joint rx ry) w s t ↔ Path rx w s.1 t.1 ∧ Path ry w s.2 t.2 := by
  constructor
  · intro h
    induction h with
    | nil s => exact ⟨Path.nil _, Path.nil _⟩
    | cons h _ ih => exact ⟨Path.cons h.1 ih.1, Path.cons h.2 ih.2⟩
  · intro h
    rcases s with ⟨x,y⟩
    rcases t with ⟨u,v⟩
    induction w generalizing x y u v with
    | nil =>
      cases h.1
      cases h.2
      exact Path.nil _
    | cons a w ih =>
      cases h.1 with
      | cons hx hxs =>
        cases h.2 with
        | cons hy hys =>
          exact Path.cons (show joint rx ry a (x,y) (_,_) from ⟨hx,hy⟩)
            (ih _ _ _ _ ⟨hxs,hys⟩)

-- An abstract physical realization. A transition can stand for a full
-- priced route, including any change of representative in the fibre.
structure Realization {A X Y S : Type} (rx : A → X → X → Prop)
    (ry : A → Y → Y → Prop) (r : A → S → S → Prop) where
  key : S → X × Y
  project : ∀ a s t, r a s t → joint rx ry a (key s) (key t)
  lift : ∀ a s x y, rx a (key s).1 x → ry a (key s).2 y →
    ∃ t, r a s t ∧ key t = (x,y)

namespace Realization
variable {A X Y S : Type} {rx : A → X → X → Prop} {ry : A → Y → Y → Prop}
    {r : A → S → S → Prop} (f : Realization rx ry r)

theorem project_path {w : List A} {s t : S} (h : Path r w s t) :
    Path (joint rx ry) w (f.key s) (f.key t) := by
  induction h with
  | nil s => exact Path.nil _
  | cons h _ ih => exact Path.cons (f.project _ _ _ h) ih

theorem lift_path (w : List A) (s : S) (x : X) (y : Y)
    (hx : Path rx w (f.key s).1 x) (hy : Path ry w (f.key s).2 y) :
    ∃ t, Path r w s t ∧ f.key t = (x,y) := by
  have hj : Path (joint rx ry) w (f.key s) (x,y) := split.mpr ⟨hx,hy⟩
  have aux : ∀ {w : List A} {u v : X × Y}, Path (joint rx ry) w u v →
      ∀ s, f.key s = u → ∃ t, Path r w s t ∧ f.key t = v := by
    intro w u v h
    induction h with
    | nil u => exact fun s hs => ⟨s, Path.nil _, hs⟩
    | @cons a w u v z huv _ ih =>
      intro s hs
      obtain ⟨t, ht, hk⟩ := f.lift a s v.1 v.2
        (by rw [hs]; exact huv.1) (by rw [hs]; exact huv.2)
      have hk' : f.key t = v := hk
      obtain ⟨q, hq, he⟩ := ih t hk'
      exact ⟨q, Path.cons ht hq, he⟩
  exact aux hj s rfl

theorem reachable_iff (w : List A) (s : S) (x : X) (y : Y) :
    (∃ t, Path r w s t ∧ f.key t = (x,y)) ↔
      Path rx w (f.key s).1 x ∧ Path ry w (f.key s).2 y := by
  constructor
  · rintro ⟨t, ht, hk⟩
    have h := split.mp (f.project_path ht)
    simpa only [hk] using h
  · exact fun h => f.lift_path w s x y h.1 h.2
end Realization

-- Only when the X-neighbourhood is label-independent may the two
-- existential choices be separated. Without this premise the product
-- of the two unions can introduce unreachable pairs.
theorem one_step_independent {A X Y : Type} {rx : A → X → X → Prop}
    {ry : A → Y → Y → Prop}
    (same : ∀ a b x z, rx a x z ↔ rx b x z) (a₀ : A) (x x' : X) (y y' : Y) :
    (∃ a, joint rx ry a (x,y) (x',y')) ↔
      rx a₀ x x' ∧ ∃ a, ry a y y' := by
  constructor
  · rintro ⟨a, hx, hy⟩
    exact ⟨(same a a₀ x x').mp hx, a, hy⟩
  · rintro ⟨hx, a, hy⟩
    exact ⟨a, (same a₀ a x x').mp hx, hy⟩

#print axioms split
#print axioms Realization.reachable_iff
#print axioms one_step_independent
end Fto.Construct23.SynchronizedFibres
