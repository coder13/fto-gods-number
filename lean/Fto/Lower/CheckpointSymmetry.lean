import Fto.Model

/-! Transport of bounded waypoint routes under move symmetries. -/
namespace Fto.Lower.CheckpointSymmetry

def walk {S M : Type} (move : S → M → S) : S → List M → S
  | s, [] => s
  | s, m :: ms => walk move (move s m) ms

theorem walk_map {S M : Type} (move : S → M → S)
    (image : S → S) (turn : M → M)
    (commute : ∀ s m, image (move s m) = move (image s) (turn m))
    (s : S) (w : List M) :
    walk move (image s) (w.map turn) = image (walk move s w) := by
  induction w generalizing s with
  | nil => rfl
  | cons m ms ih =>
    change walk move (move (image s) (turn m)) (ms.map turn) =
      image (walk move (move s m) ms)
    rw [← commute]
    exact ih (move s m)

def Via {S M : Type} (move : S → M → S) (waypoint : S → Prop)
    (start goal : S) (a b : Nat) : Prop :=
  ∃ u v : List M, u.length ≤ a ∧ v.length ≤ b ∧
    waypoint (walk move start u) ∧ walk move (walk move start u) v = goal

theorem via_map {S M : Type} (move : S → M → S)
    (image : S → S) (turn : M → M)
    (commute : ∀ s m, image (move s m) = move (image s) (turn m))
    (waypoint : S → Prop) (preserve : ∀ s, waypoint s → waypoint (image s))
    {s t : S} {a b : Nat} (h : Via move waypoint s t a b) :
    Via move waypoint (image s) (image t) a b := by
  obtain ⟨u, v, hu, hv, hw, ht⟩ := h
  refine ⟨u.map turn, v.map turn, ?_, ?_, ?_, ?_⟩
  · simpa using hu
  · simpa using hv
  · rw [walk_map move image turn commute]
    exact preserve _ hw
  · rw [walk_map move image turn commute, walk_map move image turn commute, ht]

/-- A reversible symmetry transports an exclusion as well as a route. -/
theorem via_excluded {S M : Type} (move : S → M → S)
    (image back : S → S) (turn backTurn : M → M)
    (commute : ∀ s m, image (move s m) = move (image s) (turn m))
    (backCommute : ∀ s m, back (move s m) = move (back s) (backTurn m))
    (roundTrip : ∀ s, back (image s) = s)
    (waypoint : S → Prop) (preserve : ∀ s, waypoint s → waypoint (image s))
    (backPreserve : ∀ s, waypoint s → waypoint (back s))
    {s t : S} {a b : Nat} :
    Via move waypoint (image s) (image t) a b ↔ Via move waypoint s t a b := by
  constructor
  · intro h
    have h' := via_map move back backTurn backCommute waypoint backPreserve h
    simpa only [roundTrip] using h'
  · exact via_map move image turn commute waypoint preserve

#print axioms via_excluded
end Fto.Lower.CheckpointSymmetry
