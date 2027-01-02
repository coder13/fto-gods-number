import Fto.Lower.NearRectangle
namespace Fto.Lower.NearPair
open GlobalCheckerBBridge GlobalCheckerOrbit Algebra NearRectangle

def pairs : List (Site × Site) :=
  [(36,42),(37,52),(38,41),(39,51),(40,43),(44,53)]

def moved (f : Site → Site) (q : Site × Site) :=
  (min (f q.1) (f q.2), max (f q.1) (f q.2))
def weight (s : State) (q : Site × Site) : Nat := 8 ^ (s q.1 + s q.2 - 72)
def code (s : State) := (pairs.map (weight s)).sum

theorem sumPerm {x y : List Nat} (h : x.Perm y) : x.sum = y.sum := by
  induction h with
  | nil => rfl
  | cons _ _ ih => simp [ih]
  | swap a b l => simp [Nat.add_left_comm]
  | trans _ _ h g => exact h.trans g

theorem stable (s : State) (f : Site → Site) (h : (pairs.map (moved f)).Perm pairs) :
    code (s ∘ f) = code s := by
  have e : weight (s ∘ f) = weight s ∘ moved f := by
    funext q
    simp only [weight,Function.comp_apply,moved]
    have ord : ∀ i j : Site, (min i j = i ∧ max i j = j) ∨
        (min i j = j ∧ max i j = i) := by decide +kernel
    rcases ord (f q.1) (f q.2) with ⟨l,r⟩|⟨l,r⟩
    · rw [l,r]
    · rw [l,r,Nat.add_comm (s (f q.2))]
  unfold code
  rw [e,← List.map_map]
  exact sumPerm (h.map _)

theorem held {s t : State} (h : block s t) : code t = code s := by
  obtain ⟨w,r,rfl⟩ := h
  have rotOK : ∀ j, (pairs.map (moved (rot j))).Perm pairs := by decide +kernel
  have moveOK : ∀ m, (pairs.map (moved (src (bMove m)))).Perm pairs := by decide +kernel
  refine (stable (run s (w.map bMove)) _ (rotOK r)).trans ?_
  change code (run s (w.map bMove)) = code s
  induction w generalizing s with
  | nil => rfl
  | cons m w ih => exact (@ih (step s (bMove m))).trans (stable s _ (moveOK m))

theorem same (s : State) {w v : List Shift} (e : eWord w = eWord v) :
    code (run s (w.map move)) = code (run s (v.map move)) := by
  have cover : ∀ q ∈ pairs, ∃ f i g j, q = (ringSite 1 f i,ringSite 1 g j) := by decide +kernel
  apply congrArg List.sum
  apply List.map_congr_left
  intro q h
  obtain ⟨f,i,g,j,rfl⟩ := cover q h
  simp only [weight,rings,e]

def stamp (i : NearRectangle.Input) :=
  code (run (base i).val ((BlockLadder.path i.a).map move))

theorem stamped {i : NearRectangle.Input} {t : LegalCoordinates.Position} (h : anchor i t) :
    code t.val = stamp i := by
  obtain ⟨w,ew,_,hw⟩ := h
  have pathEq : ∀ a, eWord (BlockLadder.path a) = a := by decide +kernel
  rw [← hw]
  exact same _ (ew.trans (pathEq i.a).symm)

def key (i : Input) := (label i, stamp i)

theorem joint (l : List Input) (ok : ∀ i ∈ l, valid i) (d : (l.map key).Nodup) :
    RegionMass.HasMass (area l) (l.length*(11519*933088)) ∧ RegionMass.Sound (area l) 23 := by
  apply compileBy key _ l ok d
  intro i j t u h g b
  exact Prod.ext ((owns g).symm.trans ((BlockRelabel.preserved b).trans (owns h)))
    ((stamped g).symm.trans ((held b).trans (stamped h)))

#print axioms joint
#print axioms held
#print axioms stamped
end Fto.Lower.NearPair
