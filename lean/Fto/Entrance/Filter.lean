import Fto.Entrance.Check

namespace Fto.Physical.Family

/-- Some edge keys admit 47 different centre rows. Reject rows whose first
six B bytes disagree before asking the kernel to check all 60 sites. -/
def filterCovered (d : Join.Index) (s : State) :=
  let k := s 45 + 256*(s 46 + 256*(s 47 + 256*(s 48 + 256*(s 49 + 256*s 50))))
  (d.find (Join.key s)).any fun v =>
    ((v >>> 360) % (2^48) == k) &&
    decide (∀ i : Site, Projection.centre true i → readSite v i = s i)

theorem filterSound {d : Join.Index} {s : State} (h : filterCovered d s = true) :
    entranceCovered d s = true := by
  obtain ⟨v,hv,hc⟩ := List.any_eq_true.mp h
  exact List.any_eq_true.mpr ⟨v,hv,(Bool.and_eq_true _ _).mp hc |>.2⟩

/-- Each decision checks just the 48 relabelings of a fixed rotation. -/
def rotationCovered (r : Join.Row) (a : Symmetry.Rotation) : Prop :=
  ∀ b : Symmetry.Relabeling,
    let z := Symmetry.act (a,b) (readSite r.raw)
    24 ≤ z 45 → filterCovered Join.J11.index z = true

theorem allRotations (r : Join.Row)
    (h0 : rotationCovered r 0) (h1 : rotationCovered r 1)
    (h2 : rotationCovered r 2) (h3 : rotationCovered r 3)
    (h4 : rotationCovered r 4) (h5 : rotationCovered r 5)
    (h6 : rotationCovered r 6) (h7 : rotationCovered r 7)
    (h8 : rotationCovered r 8) (h9 : rotationCovered r 9)
    (h10 : rotationCovered r 10) (h11 : rotationCovered r 11)
    : checkEntranceRow Join.J11.index r := by
  intro a b z h
  apply filterSound
  have cases12 : ∀ x : Symmetry.Rotation,
      x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 ∨ x = 4 ∨ x = 5 ∨
      x = 6 ∨ x = 7 ∨ x = 8 ∨ x = 9 ∨ x = 10 ∨ x = 11 := by decide
  rcases cases12 a with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl
  · exact h0 b h
  · exact h1 b h
  · exact h2 b h
  · exact h3 b h
  · exact h4 b h
  · exact h5 b h
  · exact h6 b h
  · exact h7 b h
  · exact h8 b h
  · exact h9 b h
  · exact h10 b h
  · exact h11 b h

end Fto.Physical.Family
